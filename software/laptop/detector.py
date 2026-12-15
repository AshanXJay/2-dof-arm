"""Object detection with a YOLO model from the ultralytics package."""


class ObjectDetector:
    def __init__(self, target, model="yolo11n.pt", confidence=0.4):
        from ultralytics import YOLO  # imported here so the other tools work without it

        self.model = YOLO(model)  # downloads the model the first time
        names = self.model.names
        self.class_ids = [i for i, name in names.items() if name == target]
        if not self.class_ids:
            raise ValueError("model has no class %r; choose one of: %s" % (
                target, ", ".join(sorted(names.values()))))
        self.target = target
        self.confidence = confidence

    def find(self, frame):
        """Returns the most confident box as (x1, y1, x2, y2, confidence), or None."""
        result = self.model.predict(frame, classes=self.class_ids, conf=self.confidence,
                                    verbose=False)[0]
        if len(result.boxes) == 0:
            return None
        best = int(result.boxes.conf.argmax())
        x1, y1, x2, y2 = (float(v) for v in result.boxes.xyxy[best])
        return x1, y1, x2, y2, float(result.boxes.conf[best])
