// Arm controller for the 2-DOF pan-tilt laser arm (two SG90 servos).
//
// The laptop finds the object and the laser dot in the camera image and sends the pixel
// error between them. This sketch turns that error into servo steps and moves the servos.
//
// One "step" is 1 microsecond of servo pulse width (about 0.1 degree on an SG90).
// Calibration measures how many pixels the laser dot moves per step of each servo. The four
// numbers form a 2 x 2 matrix J (pixels per step), saved in EEPROM:
//
//   [dx]   [J11 J12] [d_pan ]      dx, dy: dot movement in the image, in pixels
//   [dy] = [J21 J22] [d_tilt]      d_pan, d_tilt: servo movement, in steps
//
// To move the dot by a pixel error e, the servos move by GAIN * inverse(J) * e.
//
// Serial, 115200 baud, one command per line. Every command gets exactly one reply line
// starting with OK or ERR. Lines starting with # are information only.
//
//   E ex ey          move to reduce the pixel error (target minus laser), needs calibration
//   M dpan dtilt     move by a number of steps (used by calibration)
//   A pan tilt       move to absolute pulse widths in microseconds
//   H                home: both servos to the centre
//   K j11 j12 j21 j22   store the calibration matrix (pixels per step) in EEPROM
//   Q                report position and calibration
//
// Movement replies (E, M, A, H) are sent once the servos have arrived and settled:
//   OK <pan_us> <tilt_us> [LIMIT]
// LIMIT means a travel limit stopped the move short.

#include <Servo.h>
#include <EEPROM.h>

// ----------------------------- SETTINGS -----------------------------
const uint8_t PAN_PIN = 9;
const uint8_t TILT_PIN = 10;

const int PAN_CENTER_US = 1500;   // servo pulse with the arm at the home pose
const int TILT_CENTER_US = 1500;

// Travel limits. About 10 us per degree on an SG90; check on your servos.
// Pan: the arm is collision-free from -90 to +90 degrees.
const int PAN_MIN_US = 600;
const int PAN_MAX_US = 2400;
// Tilt: kept to about +/-25 degrees so the laser never reaches the webcam (see README).
// Widen the upward side once you know which direction is up on your build.
const int TILT_MIN_US = 1220;
const int TILT_MAX_US = 1780;

const float GAIN = 0.6;           // fraction of the error corrected per command (0-1)
const int MAX_STEP_US = 80;       // largest move per E command, per servo
const int SLEW_US_PER_TICK = 6;   // speed: steps per 10 ms tick (about 55 degrees/s)
const unsigned long TICK_MS = 10;
const unsigned long SETTLE_MS = 150;  // wait after arriving, so the servo and camera catch up
// --------------------------------------------------------------------

const uint16_t CAL_MAGIC = 0xA27B;
struct Calibration {
  uint16_t magic;
  float j[4];  // J11, J12, J21, J22 in pixels per step
};

Servo panServo, tiltServo;
int panNow = PAN_CENTER_US, tiltNow = TILT_CENTER_US;        // pulse being sent now
int panTarget = PAN_CENTER_US, tiltTarget = TILT_CENTER_US;  // where we are heading
bool replyPending = false;
bool hitLimit = false;
unsigned long arrivedAt = 0;
unsigned long lastTick = 0;

Calibration cal;
float jinv[4];
bool calibrated = false;

char line[64];
uint8_t lineLen = 0;

bool setCalibration(const float j[4]) {
  float det = j[0] * j[3] - j[1] * j[2];
  if (fabs(det) < 1e-9) return false;  // the two servos move the dot along the same line
  jinv[0] = j[3] / det;
  jinv[1] = -j[1] / det;
  jinv[2] = -j[2] / det;
  jinv[3] = j[0] / det;
  for (uint8_t i = 0; i < 4; i++) cal.j[i] = j[i];
  calibrated = true;
  return true;
}

int clampInt(long v, int lo, int hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return (int)v;
}

// Sets a new target, clipped to the travel limits. The reply is sent on arrival.
void moveTo(long pan, long tilt) {
  panTarget = clampInt(pan, PAN_MIN_US, PAN_MAX_US);
  tiltTarget = clampInt(tilt, TILT_MIN_US, TILT_MAX_US);
  hitLimit = (panTarget != pan) || (tiltTarget != tilt);
  replyPending = true;
  arrivedAt = 0;
}

int stepToward(int now, int target) {
  if (now < target) return min(now + SLEW_US_PER_TICK, target);
  if (now > target) return max(now - SLEW_US_PER_TICK, target);
  return now;
}

void printCalibration() {
  for (uint8_t i = 0; i < 4; i++) {
    Serial.print(' ');
    Serial.print(cal.j[i], 5);
  }
}

// Splits the line into up to 5 tokens: the command letter and its numbers.
uint8_t tokenize(char *s, char *tok[], uint8_t maxTok) {
  uint8_t n = 0;
  char *p = strtok(s, " \t,");
  while (p && n < maxTok) {
    tok[n++] = p;
    p = strtok(NULL, " \t,");
  }
  return n;
}

void handleLine(char *s) {
  char *tok[6];
  uint8_t n = tokenize(s, tok, 6);
  if (n == 0) return;
  if (replyPending) {
    Serial.println(F("ERR busy"));
    return;
  }
  char cmd = toupper(tok[0][0]);
  switch (cmd) {
    case 'E': {
      if (n != 3) { Serial.println(F("ERR usage: E ex ey")); return; }
      if (!calibrated) { Serial.println(F("ERR not calibrated")); return; }
      float ex = atof(tok[1]), ey = atof(tok[2]);
      float dp = GAIN * (jinv[0] * ex + jinv[1] * ey);
      float dt = GAIN * (jinv[2] * ex + jinv[3] * ey);
      dp = constrain(dp, -MAX_STEP_US, MAX_STEP_US);
      dt = constrain(dt, -MAX_STEP_US, MAX_STEP_US);
      moveTo(panTarget + lround(dp), tiltTarget + lround(dt));
      return;
    }
    case 'M':
      if (n != 3) { Serial.println(F("ERR usage: M dpan dtilt")); return; }
      moveTo(panTarget + atol(tok[1]), tiltTarget + atol(tok[2]));
      return;
    case 'A':
      if (n != 3) { Serial.println(F("ERR usage: A pan_us tilt_us")); return; }
      moveTo(atol(tok[1]), atol(tok[2]));
      return;
    case 'H':
      moveTo(PAN_CENTER_US, TILT_CENTER_US);
      return;
    case 'K': {
      if (n != 5) { Serial.println(F("ERR usage: K j11 j12 j21 j22")); return; }
      float j[4];
      for (uint8_t i = 0; i < 4; i++) j[i] = atof(tok[i + 1]);
      if (!setCalibration(j)) { Serial.println(F("ERR matrix cannot be inverted")); return; }
      cal.magic = CAL_MAGIC;
      EEPROM.put(0, cal);
      Serial.print(F("OK saved"));
      printCalibration();
      Serial.println();
      return;
    }
    case 'Q':
      Serial.print(F("OK "));
      Serial.print(panTarget);
      Serial.print(' ');
      Serial.print(tiltTarget);
      if (calibrated) {
        Serial.print(F(" cal"));
        printCalibration();
      } else {
        Serial.print(F(" uncalibrated"));
      }
      Serial.println();
      return;
    default:
      Serial.println(F("ERR unknown command"));
  }
}

void setup() {
  Serial.begin(115200);
  panServo.writeMicroseconds(panNow);   // set the pulse before attach, so it does not jump
  tiltServo.writeMicroseconds(tiltNow);
  panServo.attach(PAN_PIN);
  tiltServo.attach(TILT_PIN);
  EEPROM.get(0, cal);
  if (cal.magic != CAL_MAGIC || !setCalibration(cal.j)) {
    calibrated = false;
    for (uint8_t i = 0; i < 4; i++) cal.j[i] = 0;
  }
  Serial.println(calibrated ? F("# arm_controller ready, calibrated")
                            : F("# arm_controller ready, not calibrated"));
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      line[lineLen] = '\0';
      handleLine(line);
      lineLen = 0;
    } else if (lineLen < sizeof(line) - 1) {
      line[lineLen++] = c;
    }
  }

  unsigned long now = millis();
  if (now - lastTick >= TICK_MS) {
    lastTick = now;
    panNow = stepToward(panNow, panTarget);
    tiltNow = stepToward(tiltNow, tiltTarget);
    panServo.writeMicroseconds(panNow);
    tiltServo.writeMicroseconds(tiltNow);
  }

  if (replyPending && panNow == panTarget && tiltNow == tiltTarget) {
    if (arrivedAt == 0) arrivedAt = now | 1;  // never 0 once set
    if (now - arrivedAt >= SETTLE_MS) {
      replyPending = false;
      Serial.print(F("OK "));
      Serial.print(panTarget);
      Serial.print(' ');
      Serial.print(tiltTarget);
      if (hitLimit) Serial.print(F(" LIMIT"));
      Serial.println();
    }
  }
}
