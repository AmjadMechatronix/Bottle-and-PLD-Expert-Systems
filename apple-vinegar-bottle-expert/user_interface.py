import tkinter as tk
from tkinter import ttk


class ExpertSystemUI:

    def __init__(self, engine):

        self.engine = engine

        self.root = tk.Tk() #انشاء نافذة وتخزينها  

        self.root.title("Apple Vinegar Expert System") #عنوان النافذة 

        self.root.geometry("1000x1000") #حجم النافذة 

        self.create_widgets()#استدعاء دالة انشاء الواجهة الرسومية


    #دالة انشاء الواجهة الرسومية


    def create_widgets(self):

        title = ttk.Label(
            self.root,
            text="نظام خبير لتشخيص أعطال خط إنتاج وتعبئة خل التفاح",
            font=("Arial", 20, "bold")
        )

        title.pack(pady=100)#ارتفاع من اعلى الواجهه

        ttk.Label(self.root, text="حالة المحرك" ).pack()

        self.motor_var = tk.BooleanVar(value=True)


#زر البوكس الاول
        ttk.Checkbutton(
            self.root,
            text="Motor ON",
            variable=self.motor_var
        ).pack()

        ttk.Label(
            self.root,
            text="هل توجد قارورة على السير؟").pack(pady=(10, 10))


        self.bottle_var = tk.BooleanVar(value=True)

        ttk.Checkbutton(
            self.root,
            text="Bottle Present",
            variable=self.bottle_var
        ).pack()

        ttk.Label(
            self.root,
            text="هل السير يتحرك؟"
        ).pack(pady=(20, 0))

        self.conveyor_var = tk.BooleanVar(value=False)

        ttk.Checkbutton(
            self.root,
            text="Conveyor Moving",
            variable=self.conveyor_var
        ).pack()

        ttk.Button(
            self.root,
            text="🔍 تشخيص الحالة",
            command=self.run_diagnosis
        ).pack(pady=30)

        self.result = tk.Text(
            self.root,
            height=12,
            width=80
        )

        self.result.pack()

    def run_diagnosis(self):

        facts = {
            "motor_on": self.motor_var.get(),
            "bottle_present": self.bottle_var.get(),
            "conveyor_moving": self.conveyor_var.get(),
            "encoder_speed": 0
        }

        results = self.engine.diagnose(facts)

        self.result.delete("1.0", tk.END)

        if not results:

            self.result.insert(
                tk.END,
                "🟢 لم يتم اكتشاف عطل مطابق للقواعد."
            )

            return

        for result in results:

            self.result.insert(
                tk.END,
                f"🔴 العطل: {result['fault_ar']}\n"
            )

            self.result.insert(
                tk.END,
                f"المحطة: {result['station']}\n"
            )

            self.result.insert(
                tk.END,
                f"الخطورة: {result['severity']}\n\n"
            )

            self.result.insert(
                tk.END,
                "الأسباب المحتملة:\n"
            )

            for cause in result["causes"]:
                self.result.insert(
                    tk.END,
                    f"• {cause}\n"
                )

            self.result.insert(
                tk.END,
                "\nالإجراء المقترح:\n"
            )

            for action in result["recommendation"]:
                self.result.insert(
                    tk.END,
                    f"• {action}\n"
                )

            self.result.insert(
                tk.END,
                "\n" + "-" * 60 + "\n\n"
            )

    def run(self):
        self.root.mainloop()