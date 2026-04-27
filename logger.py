class EventLogger:
    def __init__(self, text_widget):
        self.text = text_widget

    def log(self, msg):
        self.text.insert("end", msg + "\n")
        self.text.see("end")
