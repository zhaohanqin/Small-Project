import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import math

class CircumferenceCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("椭圆和圆的周长计算器")
        self.root.geometry("800x700")
        self.root.configure(bg='#f0f0f0')
        
        # 数据存储
        self.circle_circumferences = {}
        self.ellipse_circumferences = {}
        self.circle_count = 0
        self.ellipse_count = 0
        
        # 创建界面
        self.create_widgets()
        
    def meters_to_cm(self, length_meters):
        """将米转换为公分（厘米）"""
        return length_meters * 100
    
    def calculate_circle_circumference(self, diameter_meters):
        """计算圆的周长（单位：米）"""
        self.circle_count += 1
        circumference = math.pi * diameter_meters
        self.circle_circumferences[f"circle_circumference_{self.circle_count}"] = circumference
        return circumference
    
    def calculate_ellipse_circumference(self, major_diameter_m, minor_diameter_m):
        """根据长轴直径和短轴直径计算椭圆周长（单位：米）"""
        self.ellipse_count += 1
        a = major_diameter_m / 2  # 半长轴
        b = minor_diameter_m / 2  # 半短轴
        h = ((a - b)**2) / ((a + b)**2)
        circumference = math.pi * (a + b) * (1 + (3 * h) / (10 + math.sqrt(4 - 3 * h)))
        self.ellipse_circumferences[f"ellipse_circumference_{self.ellipse_count}"] = circumference
        return circumference
    
    def create_widgets(self):
        # 主标题
        title_label = tk.Label(self.root, text="椭圆和圆的周长计算器", 
                              font=("Arial", 20, "bold"), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=20)
        
        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # 左侧计算区域
        left_frame = ttk.LabelFrame(main_frame, text="周长计算", padding=15)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # 计算类型选择
        calc_type_frame = ttk.Frame(left_frame)
        calc_type_frame.pack(fill='x', pady=(0, 15))
        
        ttk.Label(calc_type_frame, text="计算类型:").pack(side='left')
        self.calc_type = tk.StringVar(value="circle")
        ttk.Radiobutton(calc_type_frame, text="圆", variable=self.calc_type, 
                       value="circle", command=self.on_calc_type_change).pack(side='left', padx=(10, 5))
        ttk.Radiobutton(calc_type_frame, text="椭圆", variable=self.calc_type, 
                       value="ellipse", command=self.on_calc_type_change).pack(side='left', padx=5)
        
        # 参数输入区域
        self.params_frame = ttk.Frame(left_frame)
        self.params_frame.pack(fill='x', pady=(0, 15))
        
        # 圆的参数
        self.circle_params = ttk.Frame(self.params_frame)
        ttk.Label(self.circle_params, text="圆的直径 (米):").pack(anchor='w')
        self.circle_diameter = ttk.Entry(self.circle_params, width=20)
        self.circle_diameter.pack(fill='x', pady=(5, 0))
        
        # 椭圆的参数
        self.ellipse_params = ttk.Frame(self.params_frame)
        ttk.Label(self.ellipse_params, text="椭圆的长轴直径 (米):").pack(anchor='w')
        self.ellipse_major = ttk.Entry(self.ellipse_params, width=20)
        self.ellipse_major.pack(fill='x', pady=(5, 10))
        ttk.Label(self.ellipse_params, text="椭圆的短轴直径 (米):").pack(anchor='w')
        self.ellipse_minor = ttk.Entry(self.ellipse_params, width=20)
        self.ellipse_minor.pack(fill='x', pady=(5, 0))
        
        # 初始显示圆的参数
        self.circle_params.pack(fill='x')
        
        # 计算按钮
        calc_button = ttk.Button(left_frame, text="计算周长", command=self.calculate_circumference)
        calc_button.pack(fill='x', pady=(0, 15))
        
        # 结果显示
        result_frame = ttk.LabelFrame(left_frame, text="计算结果", padding=10)
        result_frame.pack(fill='both', expand=True)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, height=8, width=40)
        self.result_text.pack(fill='both', expand=True)
        
        # 右侧分段区域
        right_frame = ttk.LabelFrame(main_frame, text="周长分段", padding=15)
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # 分段类型选择
        segment_type_frame = ttk.Frame(right_frame)
        segment_type_frame.pack(fill='x', pady=(0, 15))
        
        ttk.Label(segment_type_frame, text="分段类型:").pack(side='left')
        self.segment_type = tk.StringVar(value="circle")
        ttk.Radiobutton(segment_type_frame, text="圆", variable=self.segment_type, 
                       value="circle", command=self.update_segment_list).pack(side='left', padx=(10, 5))
        ttk.Radiobutton(segment_type_frame, text="椭圆", variable=self.segment_type, 
                       value="ellipse", command=self.update_segment_list).pack(side='left', padx=5)
        
        # 选择要分段的图形
        ttk.Label(right_frame, text="选择要分段的图形:").pack(anchor='w', pady=(0, 5))
        self.segment_listbox = tk.Listbox(right_frame, height=6)
        self.segment_listbox.pack(fill='x', pady=(0, 15))
        
        # 分段数量输入
        ttk.Label(right_frame, text="分段数量:").pack(anchor='w')
        self.segment_count = ttk.Spinbox(right_frame, from_=1, to=10000, increment=1, width=10)
        self.segment_count.set(1)
        self.segment_count.pack(anchor='w', pady=(5, 15))
        
        # 分段计算按钮
        self.segment_button = ttk.Button(right_frame, text="计算分段", command=self.calculate_segment)
        self.segment_button.pack(fill='x', pady=(0, 10))
        
        # 清空当前类型记录按钮
        self.clear_button = ttk.Button(right_frame, text="清空该类型记录", command=self.clear_segment_records)
        self.clear_button.pack(fill='x', pady=(0, 15))
        
        # 分段结果显示
        segment_result_frame = ttk.LabelFrame(right_frame, text="分段结果", padding=10)
        segment_result_frame.pack(fill='both', expand=True)
        
        self.segment_result_text = scrolledtext.ScrolledText(segment_result_frame, height=6, width=30)
        self.segment_result_text.pack(fill='both', expand=True)
        
        # 初始化分段列表
        self.update_segment_list()
    
    def on_calc_type_change(self):
        """计算类型改变时的处理"""
        if self.calc_type.get() == "circle":
            self.ellipse_params.pack_forget()
            self.circle_params.pack(fill='x')
        else:
            self.circle_params.pack_forget()
            self.ellipse_params.pack(fill='x')
    
    def update_segment_list(self):
        """更新分段选择列表"""
        self.segment_listbox.delete(0, tk.END)
        
        if self.segment_type.get() == "circle":
            records = list(self.circle_circumferences.items())
            for i, (key, circumference) in enumerate(records):
                self.segment_listbox.insert(tk.END, f"圆{i+1}: {self.meters_to_cm(circumference):.2f}公分")
        else:
            records = list(self.ellipse_circumferences.items())
            for i, (key, circumference) in enumerate(records):
                self.segment_listbox.insert(tk.END, f"椭圆{i+1}: {self.meters_to_cm(circumference):.2f}公分")
        
        # 根据是否有记录控制列表和按钮的状态
        if len(records) == 0:
            self.segment_listbox.insert(tk.END, "暂无记录")
            self.segment_listbox.config(state=tk.DISABLED)
            self.segment_button.state(["disabled"]) 
            self.clear_button.state(["disabled"]) 
        else:
            self.segment_listbox.config(state=tk.NORMAL)
            self.segment_button.state(["!disabled"]) 
            self.clear_button.state(["!disabled"]) 
    
    def calculate_circumference(self):
        """计算周长"""
        try:
            if self.calc_type.get() == "circle":
                diameter = float(self.circle_diameter.get())
                if diameter <= 0:
                    messagebox.showerror("错误", "直径必须为正数")
                    return
                
                circumference = self.calculate_circle_circumference(diameter)
                result = f"圆的周长为：{circumference:.6f} 米\n"
                result += f"圆的周长为：{self.meters_to_cm(circumference):.2f} 公分\n"
                result += f"已保存为圆{self.circle_count}\n"
                
            else:
                major_d = float(self.ellipse_major.get())
                minor_d = float(self.ellipse_minor.get())
                if major_d <= 0 or minor_d <= 0:
                    messagebox.showerror("错误", "长轴和短轴直径必须为正数")
                    return
                
                circumference = self.calculate_ellipse_circumference(major_d, minor_d)
                result = f"椭圆的近似周长为：{circumference:.6f} 米\n"
                result += f"椭圆的近似周长为：{self.meters_to_cm(circumference):.2f} 公分\n"
                result += f"已保存为椭圆{self.ellipse_count}\n"
            
            # 显示结果
            self.result_text.insert(tk.END, result + "-" * 40 + "\n")
            self.result_text.see(tk.END)
            
            # 更新分段列表
            self.update_segment_list()
            
            # 清空输入框
            if self.calc_type.get() == "circle":
                self.circle_diameter.delete(0, tk.END)
            else:
                self.ellipse_major.delete(0, tk.END)
                self.ellipse_minor.delete(0, tk.END)
                
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
    
    def calculate_segment(self):
        """计算分段"""
        try:
            # 获取选择的索引
            selection = self.segment_listbox.curselection()
            if not selection:
                messagebox.showwarning("警告", "请先选择一个图形")
                return
            
            selected_index = selection[0]
            
            # 获取分段数量
            segment_count = int(self.segment_count.get())
            if segment_count <= 0:
                messagebox.showerror("错误", "分段数量必须为正整数")
                return
            
            # 计算分段
            if self.segment_type.get() == "circle":
                key = f"circle_circumference_{selected_index + 1}"
                circumference_m = self.circle_circumferences[key]
                circumference_cm = self.meters_to_cm(circumference_m)
                segmented_length = circumference_cm / segment_count
                angle = 360 / segment_count
                
                result = f"圆{selected_index + 1}的分段结果:\n"
                result += f"总周长: {circumference_cm:.2f}公分\n"
                result += f"分段数量: {segment_count}\n"
                result += f"每段长度: {segmented_length:.5f}公分\n"
                result += f"每段角度: {angle:.1f}°\n"
                
            else:
                key = f"ellipse_circumference_{selected_index + 1}"
                circumference_m = self.ellipse_circumferences[key]
                circumference_cm = self.meters_to_cm(circumference_m)
                segmented_length = circumference_cm / segment_count
                
                result = f"椭圆{selected_index + 1}的分段结果:\n"
                result += f"总周长: {circumference_cm:.2f}公分\n"
                result += f"分段数量: {segment_count}\n"
                result += f"每段长度: {segmented_length:.5f}公分\n"
            
            # 显示结果
            self.segment_result_text.delete(1.0, tk.END)
            self.segment_result_text.insert(tk.END, result)
            
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
        except KeyError:
            messagebox.showerror("错误", "选择的图形不存在")
    
    def clear_segment_records(self):
        """清空当前分段类型的记录，并重置计数器"""
        current_type = self.segment_type.get()
        type_text = "圆" if current_type == "circle" else "椭圆"
        if not messagebox.askyesno("确认", f"确定要清空所有{type_text}记录吗？此操作不可撤销。"):
            return
        if current_type == "circle":
            self.circle_circumferences.clear()
            self.circle_count = 0
        else:
            self.ellipse_circumferences.clear()
            self.ellipse_count = 0
        self.update_segment_list()
        self.segment_result_text.delete(1.0, tk.END)

def main():
    root = tk.Tk()
    app = CircumferenceCalculator(root)
    root.mainloop()

if __name__ == "__main__":
    main() 