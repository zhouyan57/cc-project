#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
番茄钟应用程序 - 提高工作效率的时间管理工具
使用 Pomodoro 技术：25分钟工作 + 5分钟休息，每4个循环后15分钟长休息
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import time
import threading
import winsound
from datetime import datetime


class TomatoTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("番茄钟")
        self.root.geometry("400x350")
        self.root.resizable(False, False)
        self.root.configure(bg="#f5f5f5")

        # 番茄钟设置
        self.work_duration = 25 * 60  # 25分钟
        self.short_break_duration = 5 * 60  # 5分钟
        self.long_break_duration = 15 * 60  # 15分钟
        self.pomodoro_count = 0
        self.current_duration = self.work_duration
        self.time_remaining = self.current_duration
        self.is_running = False
        self.is_paused = False
        self.timer_thread = None

        # 创建界面
        self.create_widgets()

        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_widgets(self):
        """创建应用程序界面"""
        # 标题
        title_label = tk.Label(
            self.root,
            text="番茄钟",
            font=("微软雅黑", 24, "bold"),
            bg="#f5f5f5",
            fg="#333333"
        )
        title_label.pack(pady=20)

        # 计时器显示
        self.time_label = tk.Label(
            self.root,
            text=self.format_time(self.time_remaining),
            font=("微软雅黑", 48, "bold"),
            bg="#f5f5f5",
            fg="#e74c3c"
        )
        self.time_label.pack(pady=10)

        # 模式显示
        self.mode_label = tk.Label(
            self.root,
            text="工作模式",
            font=("微软雅黑", 16),
            bg="#f5f5f5",
            fg="#34495e"
        )
        self.mode_label.pack(pady=5)

        # 番茄计数显示
        self.count_label = tk.Label(
            self.root,
            text=f"已完成: {self.pomodoro_count}/4",
            font=("微软雅黑", 12),
            bg="#f5f5f5",
            fg="#7f8c8d"
        )
        self.count_label.pack(pady=5)

        # 控制按钮框架
        button_frame = tk.Frame(self.root, bg="#f5f5f5")
        button_frame.pack(pady=20)

        # 开始/暂停按钮
        self.start_pause_button = tk.Button(
            button_frame,
            text="开始",
            command=self.toggle_timer,
            font=("微软雅黑", 12),
            width=10,
            height=2,
            bg="#2ecc71",
            fg="white",
            relief=tk.FLAT,
            activebackground="#27ae60"
        )
        self.start_pause_button.grid(row=0, column=0, padx=10)

        # 重置按钮
        self.reset_button = tk.Button(
            button_frame,
            text="重置",
            command=self.reset_timer,
            font=("微软雅黑", 12),
            width=10,
            height=2,
            bg="#95a5a6",
            fg="white",
            relief=tk.FLAT,
            activebackground="#7f8c8d"
        )
        self.reset_button.grid(row=0, column=1, padx=10)

        # 设置按钮
        self.settings_button = tk.Button(
            button_frame,
            text="设置",
            command=self.open_settings,
            font=("微软雅黑", 12),
            width=10,
            height=2,
            bg="#3498db",
            fg="white",
            relief=tk.FLAT,
            activebackground="#2980b9"
        )
        self.settings_button.grid(row=1, column=0, columnspan=2, pady=10)

        # 任务输入框
        self.task_label = tk.Label(
            self.root,
            text="当前任务:",
            font=("微软雅黑", 12),
            bg="#f5f5f5",
            fg="#34495e"
        )
        self.task_label.pack(pady=5)

        self.task_entry = tk.Entry(
            self.root,
            font=("微软雅黑", 12),
            width=30,
            bg="white",
            fg="#333333",
            relief=tk.FLAT,
            bd=1,
            highlightbackground="#bdc3c7",
            highlightcolor="#3498db"
        )
        self.task_entry.pack(pady=5)
        self.task_entry.insert(0, "专注工作")

    def format_time(self, seconds):
        """格式化时间为 MM:SS 格式"""
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes:02d}:{seconds:02d}"

    def toggle_timer(self):
        """切换计时器的开始和暂停"""
        if not self.is_running:
            self.start_timer()
        else:
            self.pause_timer()

    def start_timer(self):
        """开始计时器"""
        self.is_running = True
        self.is_paused = False
        self.start_pause_button.config(text="暂停", bg="#f39c12", activebackground="#e67e22")

        # 创建线程运行计时器
        self.timer_thread = threading.Thread(target=self.run_timer)
        self.timer_thread.daemon = True
        self.timer_thread.start()

    def pause_timer(self):
        """暂停计时器"""
        self.is_paused = True
        self.is_running = False
        self.start_pause_button.config(text="继续", bg="#2ecc71", activebackground="#27ae60")

    def reset_timer(self):
        """重置计时器"""
        self.is_running = False
        self.is_paused = False
        self.time_remaining = self.current_duration
        self.time_label.config(text=self.format_time(self.time_remaining))
        self.start_pause_button.config(text="开始", bg="#2ecc71", activebackground="#27ae60")

    def run_timer(self):
        """计时器线程运行函数"""
        while self.time_remaining > 0 and not self.is_paused:
            time.sleep(1)
            self.time_remaining -= 1

            # 更新UI
            self.root.after(0, self.update_display)

        if self.time_remaining <= 0:
            self.root.after(0, self.timer_completed)

    def update_display(self):
        """更新计时器显示"""
        self.time_label.config(text=self.format_time(self.time_remaining))

        # 根据剩余时间改变颜色
        if self.time_remaining <= 5 * 60:
            self.time_label.config(fg="#e74c3c")
        elif self.time_remaining <= 10 * 60:
            self.time_label.config(fg="#f39c12")
        else:
            self.time_label.config(fg="#2ecc71")

    def timer_completed(self):
        """计时器完成后的处理"""
        self.is_running = False
        self.start_pause_button.config(text="开始", bg="#2ecc71", activebackground="#27ae60")

        # 播放提示音
        self.play_alert()

        # 显示通知
        messagebox.showinfo("时间到", "当前任务已完成！")

        # 切换模式
        self.switch_mode()

    def switch_mode(self):
        """切换工作/休息模式"""
        if self.mode_label.cget("text") == "工作模式":
            self.pomodoro_count += 1
            self.count_label.config(text=f"已完成: {self.pomodoro_count}/4")

            # 决定是短休息还是长休息
            if self.pomodoro_count % 4 == 0:
                self.current_duration = self.long_break_duration
                self.mode_label.config(text="长休息模式", fg="#2ecc71")
                self.time_label.config(fg="#2ecc71")
            else:
                self.current_duration = self.short_break_duration
                self.mode_label.config(text="短休息模式", fg="#3498db")
                self.time_label.config(fg="#3498db")
        else:
            self.current_duration = self.work_duration
            self.mode_label.config(text="工作模式", fg="#e74c3c")
            self.time_label.config(fg="#e74c3c")

        # 重置计时器
        self.time_remaining = self.current_duration
        self.time_label.config(text=self.format_time(self.time_remaining))

    def play_alert(self):
        """播放提示音"""
        try:
            # 播放简单的蜂鸣声
            winsound.Beep(1000, 500)
            time.sleep(0.2)
            winsound.Beep(1000, 500)
        except Exception as e:
            print(f"播放声音时出错: {e}")

    def open_settings(self):
        """打开设置对话框"""
        settings = SettingsDialog(self.root, self)
        self.root.wait_window(settings.dialog)

    def on_close(self):
        """处理窗口关闭事件"""
        if self.is_running:
            self.is_running = False
            self.is_paused = True
        self.root.destroy()


class SettingsDialog:
    """设置对话框"""

    def __init__(self, parent, timer):
        self.timer = timer
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("设置")
        self.dialog.geometry("300x250")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # 居中显示
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        dialog_width = 300
        dialog_height = 250
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")

        # 创建设置界面
        self.create_widgets()

    def create_widgets(self):
        """创建设置界面"""
        # 工作时间设置
        tk.Label(self.dialog, text="工作时间 (分钟):", font=("微软雅黑", 12)).pack(pady=5)
        self.work_entry = tk.Entry(self.dialog, font=("微软雅黑", 12), width=10)
        self.work_entry.pack(pady=5)
        self.work_entry.insert(0, str(self.timer.work_duration // 60))

        # 短休息时间设置
        tk.Label(self.dialog, text="短休息 (分钟):", font=("微软雅黑", 12)).pack(pady=5)
        self.short_break_entry = tk.Entry(self.dialog, font=("微软雅黑", 12), width=10)
        self.short_break_entry.pack(pady=5)
        self.short_break_entry.insert(0, str(self.timer.short_break_duration // 60))

        # 长休息时间设置
        tk.Label(self.dialog, text="长休息 (分钟):", font=("微软雅黑", 12)).pack(pady=5)
        self.long_break_entry = tk.Entry(self.dialog, font=("微软雅黑", 12), width=10)
        self.long_break_entry.pack(pady=5)
        self.long_break_entry.insert(0, str(self.timer.long_break_duration // 60))

        # 保存按钮
        save_button = tk.Button(
            self.dialog,
            text="保存",
            command=self.save_settings,
            font=("微软雅黑", 12),
            width=10,
            bg="#3498db",
            fg="white",
            relief=tk.FLAT,
            activebackground="#2980b9"
        )
        save_button.pack(pady=15)

    def save_settings(self):
        """保存设置"""
        try:
            work = int(self.work_entry.get())
            short_break = int(self.short_break_entry.get())
            long_break = int(self.long_break_entry.get())

            if work <= 0 or short_break <= 0 or long_break <= 0:
                messagebox.showerror("错误", "时间必须大于0分钟！")
                return

            self.timer.work_duration = work * 60
            self.timer.short_break_duration = short_break * 60
            self.timer.long_break_duration = long_break * 60

            # 重置计时器到当前模式的新时间
            if self.timer.mode_label.cget("text") == "工作模式":
                self.timer.current_duration = self.timer.work_duration
            elif self.timer.mode_label.cget("text") == "短休息模式":
                self.timer.current_duration = self.timer.short_break_duration
            else:
                self.timer.current_duration = self.timer.long_break_duration

            self.timer.time_remaining = self.timer.current_duration
            self.timer.time_label.config(text=self.timer.format_time(self.timer.time_remaining))

            self.dialog.destroy()
            messagebox.showinfo("成功", "设置已保存！")

        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字！")


def main():
    """主函数"""
    root = tk.Tk()
    app = TomatoTimer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
