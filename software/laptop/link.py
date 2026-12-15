"""Serial link to the Arduino arm controller (see arduino/arm_controller)."""
import time


class ArmError(RuntimeError):
    pass


class ArmLink:
    def __init__(self, port, baud=115200, timeout=5.0):
        import serial  # pyserial

        self.ser = serial.Serial(port, baud, timeout=timeout)
        time.sleep(2.0)  # the Arduino restarts when the port opens
        self.ser.reset_input_buffer()

    def command(self, text):
        """Sends one command and returns its reply. Movement commands reply when the
        servos have arrived and settled."""
        self.ser.write((text + "\n").encode("ascii"))
        while True:
            reply = self.ser.readline().decode("ascii", errors="replace").strip()
            if not reply:
                raise ArmError("no reply to %r" % text)
            if reply.startswith("#"):
                continue  # information line
            if reply.startswith("ERR"):
                raise ArmError("%s (command %r)" % (reply, text))
            return reply

    def _position(self, reply):
        parts = reply.split()
        return int(parts[1]), int(parts[2]), "LIMIT" in parts

    def error(self, ex, ey):
        """Moves to reduce the pixel error (target minus laser). Returns (pan, tilt, limit)."""
        return self._position(self.command("E %.1f %.1f" % (ex, ey)))

    def jog(self, d_pan, d_tilt):
        return self._position(self.command("M %d %d" % (d_pan, d_tilt)))

    def home(self):
        return self._position(self.command("H"))

    def set_calibration(self, j):
        """Stores the 2 x 2 matrix of pixels per step in the Arduino's EEPROM."""
        return self.command("K %.5f %.5f %.5f %.5f" % (j[0][0], j[0][1], j[1][0], j[1][1]))

    def status(self):
        return self.command("Q")

    def close(self):
        self.ser.close()
