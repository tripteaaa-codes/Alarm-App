from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
import random
import datetime
import sys
import os
import traceback


def get_path(file):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, file)
    return os.path.join(os.path.abspath("."), file)


class AlarmApp(App):

    def build(self):
        try:
            kv_file = get_path("alarm.kv")

            if not os.path.exists(kv_file):
                print("KV file NOT found:", kv_file)

            self.root = Builder.load_file(kv_file)
            self.alarm_time = "00:07:00"   
            self.level = 1
            self.correct_count = 0

            self.root.ids.lbl.text = f"Alarm set for {self.alarm_time}"

            Clock.schedule_interval(self.check_alarm_time, 1)

            return self.root

        except Exception:
            with open("error_log.txt", "w") as f:
                f.write(traceback.format_exc())
            raise


    def check_alarm_time(self, dt):
        current_time = datetime.datetime.now().strftime("%H:%M:%S")

        if current_time == self.alarm_time:
            self.start_alarm()
            return False


    def start_alarm(self):
        self.sound = SoundLoader.load(get_path("alarm.wav"))

        if self.sound:
            self.sound.loop = True
            self.sound.play()
        else:
            print("Sound not loaded!")

        self.generate_question()


    def generate_question(self):
        if self.level == 1:
            self.a = random.randint(1, 10)
            self.b = random.randint(1, 10)
            self.answer = self.a + self.b
            self.root.ids.lbl.text = f"Level 1 (Q{self.correct_count+1}/3): {self.a} + {self.b} = ?"

        elif self.level == 2:
            self.a = random.randint(5, 15)
            self.b = random.randint(5, 15)
            self.answer = self.a * self.b
            self.root.ids.lbl.text = f"Level 2 (Q{self.correct_count+1}/3): {self.a} × {self.b} = ?"

        elif self.level == 3:
            self.a = random.randint(2, 5)
            self.seq = [self.a, self.a*2, self.a*4]
            self.answer = self.a * 8
            self.root.ids.lbl.text = f"Level 3 (Q{self.correct_count+1}/3): {self.seq}, ?"


    def check_answer(self):
        try:
            user = int(self.root.ids.user_input.text)

            if user == self.answer:
                self.correct_count += 1

                if self.correct_count < 3:
                    self.root.ids.user_input.text = ""
                    self.generate_question()
                else:
                    self.level += 1
                    self.correct_count = 0
                    self.root.ids.user_input.text = ""

                    if self.level > 3:
                        self.root.ids.lbl.text = "Alarm Stopped!"
                        if self.sound:
                            self.sound.stop()
                        return

                    self.generate_question()

            else:
                self.root.ids.lbl.text = "Wrong! Alarm continues"
                self.root.ids.user_input.text = ""

        except:
            self.root.ids.lbl.text = "Enter a valid number!"


if __name__ == "__main__":
    AlarmApp().run()