import cv2
import numpy as np
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import os

class ColorSelectiveTool:
    def __init__(self):
        self.original_image = None
        self.gray_image = None
        self.current_image = None
        self.dominant_colors = None
        self.color_masks = None
        self.selected_colors = set()
        
        # 新增：模式与全色支持
        self.extraction_mode = 'dominant'  # 'dominant' | 'all'
        self.unique_colors = None
        self.unique_color_counts = None
        self.color_to_percentage = {}
        self.selected_rgb_colors = set()
        
        # 新增：相似范围与饱和度提升
        self.similarity_tolerance = 30  # 0-255（每通道），在计算时使用 sum 距离阈值= tolerance*3
        self.saturation_boost = 1.3     # 饱和度提升倍数
        
    def extract_dominant_colors(self, image, num_colors=8):
        """提取图像中的主要颜色"""
        # 重塑图像为像素列表
        pixels = image.reshape(-1, 3)
        
        # 使用KMeans聚类找到主要颜色
        kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        # 获取颜色中心点
        colors = kmeans.cluster_centers_.astype(int)
        
        # 计算每个颜色的比例
        labels = kmeans.labels_
        color_counts = np.bincount(labels)
        color_percentages = color_counts / len(labels) * 100
        
        return colors, color_percentages
    
    def extract_all_colors(self, image):
        """提取图像中的所有唯一颜色及其占比"""
        pixels = image.reshape(-1, 3)
        unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
        percentages = counts / pixels.shape[0] * 100
        
        # 缓存统计信息
        self.unique_colors = unique_colors.astype(int)
        self.unique_color_counts = counts
        self.color_to_percentage = {tuple(color.tolist()): float(pct) for color, pct in zip(self.unique_colors, percentages)}
        return self.unique_colors, percentages
    
    def create_color_masks(self, image, colors, tolerance=30):
        """为每个主要颜色创建掩码（使用 L1 距离阈值）"""
        masks = []
        for color in colors:
            diff = np.abs(image.astype(int) - color.astype(int))
            distance = np.sum(diff, axis=2)
            mask = distance <= tolerance
            masks.append(mask)
        return masks
    
    def _boost_saturation(self, rgb_image, boost_factor):
        """返回饱和度提升后的图像（RGB -> HSV -> RGB）"""
        if boost_factor is None or boost_factor <= 1.0:
            return rgb_image
        hsv = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2HSV)
        h, s, v = cv2.split(hsv)
        s = np.clip(s.astype(np.float32) * float(boost_factor), 0, 255).astype(np.uint8)
        hsv_boosted = cv2.merge([h, s, v])
        boosted = cv2.cvtColor(hsv_boosted, cv2.COLOR_HSV2RGB)
        return boosted
    
    def apply_selective_coloring(self, original, gray, selected_colors, colors, masks, mode=None, tolerance=None, saturation_boost=None):
        """应用选择性着色，支持主色与全色模式，并在恢复区域提升饱和度"""
        result = gray.copy()
        active_mode = mode or self.extraction_mode
        tol = self.similarity_tolerance if tolerance is None else int(tolerance)
        sat_boost = self.saturation_boost if saturation_boost is None else float(saturation_boost)
        
        # 预先计算饱和度提升后的原图
        boosted_original = self._boost_saturation(original, sat_boost)
        
        if active_mode == 'dominant':
            if masks is None or not selected_colors:
                return result
            for i in selected_colors:
                if i < len(masks):
                    mask = masks[i]
                    result[mask] = boosted_original[mask]
            return result
        
        # 全色模式：selected_colors 为 RGB 元组集合/列表，使用 L1 距离阈值 tol*3
        if not selected_colors:
            return result
        sum_threshold = int(tol) * 3
        combined_mask = np.zeros(result.shape[:2], dtype=bool)
        original_int = original.astype(int)
        for rgb in selected_colors:
            color_arr = np.array(rgb, dtype=int)
            distance = np.sum(np.abs(original_int - color_arr), axis=2)
            mask = distance <= sum_threshold
            combined_mask |= mask
        result[combined_mask] = boosted_original[combined_mask]
        return result
    
    def process_image(self, image_path, num_colors=8, mode=None):
        """处理单张图像"""
        # 读取图像
        self.original_image = cv2.imread(image_path)
        self.original_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
        
        # 转换为灰度图
        gray = cv2.cvtColor(self.original_image, cv2.COLOR_RGB2GRAY)
        self.gray_image = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
        self.current_image = self.gray_image.copy()
        
        # 设置模式
        if mode is not None:
            self.extraction_mode = mode
        
        # 清空选择
        self.selected_colors.clear()
        self.selected_rgb_colors.clear()
        
        if self.extraction_mode == 'dominant':
            # 提取主要颜色
            self.dominant_colors, percentages = self.extract_dominant_colors(
                self.original_image, num_colors
            )
            # 根据当前相似范围生成掩码（L1 距离阈值 = tolerance*3）
            l1_threshold = int(self.similarity_tolerance) * 3
            self.color_masks = self.create_color_masks(
                self.original_image, self.dominant_colors, tolerance=l1_threshold
            )
            return self.dominant_colors, percentages
        else:
            # 提取所有唯一颜色
            all_colors, percentages = self.extract_all_colors(self.original_image)
            # 全色模式不预先创建掩码
            self.dominant_colors = None
            self.color_masks = None
            return all_colors, percentages
    
    def process_video(self, video_path, output_path, selected_colors, num_colors=8, mode=None):
        """处理视频"""
        cap = cv2.VideoCapture(video_path)
        
        # 获取视频属性
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # 创建视频写入器
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_count = 0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        active_mode = mode or self.extraction_mode
        
        reference_colors = None
        if active_mode == 'dominant':
            # 从第一帧提取颜色信息
            ret, first_frame = cap.read()
            if ret:
                first_frame_rgb = cv2.cvtColor(first_frame, cv2.COLOR_BGR2RGB)
                reference_colors, _ = self.extract_dominant_colors(first_frame_rgb, num_colors)
            # 重置视频到开始
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        else:
            # 全色模式无需参考颜色
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        l1_threshold = int(self.similarity_tolerance) * 3
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # 转换颜色空间
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 创建灰度版本
            gray = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2GRAY)
            gray_rgb = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
            
            if active_mode == 'dominant':
                # 为当前帧创建颜色掩码，使用当前相似范围
                current_masks = self.create_color_masks(frame_rgb, reference_colors, tolerance=l1_threshold)
                result = self.apply_selective_coloring(
                    frame_rgb, gray_rgb, selected_colors, reference_colors, current_masks,
                    mode='dominant', tolerance=self.similarity_tolerance, saturation_boost=self.saturation_boost
                )
            else:
                # 全色模式：selected_colors 为 RGB 集合
                result = self.apply_selective_coloring(
                    frame_rgb, gray_rgb, selected_colors, None, None,
                    mode='all', tolerance=self.similarity_tolerance, saturation_boost=self.saturation_boost
                )
            
            # 转换回BGR并写入
            result_bgr = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)
            out.write(result_bgr)
            
            frame_count += 1
            if frame_count % 30 == 0:  # 每30帧显示一次进度
                print(f"处理进度: {frame_count}/{total_frames} ({frame_count/total_frames*100:.1f}%)")
        
        cap.release()
        out.release()
        print("视频处理完成！")

class ColorSelectorGUI:
    def __init__(self):
        self.tool = ColorSelectiveTool()
        self.root = tk.Tk()
        self.root.title("颜色选择性着色工具")
        self.root.geometry("1200x800")
        
        # 显示缩放参数用于点击拾色
        self.display_scale = 1.0
        self.display_image_shape = None
        
        # 新增：相似范围与饱和度控制变量
        self.tolerance_var = tk.IntVar(value=30)
        self.saturation_var = tk.IntVar(value=130)  # 百分比 100-300
        
        self.setup_gui()
        
    def setup_gui(self):
        """设置图形界面"""
        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 控制面板
        control_frame = ttk.LabelFrame(main_frame, text="控制面板", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 文件选择按钮
        ttk.Button(control_frame, text="选择图像", 
                  command=self.select_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="选择视频", 
                  command=self.select_video).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="重置", 
                  command=self.reset).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="保存结果", 
                  command=self.save_result).pack(side=tk.LEFT, padx=5)
        
        # 提取模式
        ttk.Label(control_frame, text="提取模式:").pack(side=tk.LEFT, padx=(20, 5))
        self.mode_var = tk.StringVar(value='dominant')
        ttk.Radiobutton(control_frame, text="主色(KMeans)", value='dominant', variable=self.mode_var, command=self.update_mode_ui).pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(control_frame, text="全色(唯一颜色)", value='all', variable=self.mode_var, command=self.update_mode_ui).pack(side=tk.LEFT, padx=2)
        
        # 颜色数量选择（仅主色模式有效）
        ttk.Label(control_frame, text="颜色数量:").pack(side=tk.LEFT, padx=(20, 5))
        self.color_count_var = tk.StringVar(value="8")
        self.color_spinbox = ttk.Spinbox(control_frame, from_=4, to=64, width=5, 
                                       textvariable=self.color_count_var)
        self.color_spinbox.pack(side=tk.LEFT, padx=5)
        
        # 相似范围滑块（0-255，每通道），影响主色掩码和全色选择
        ttk.Label(control_frame, text="相似范围:").pack(side=tk.LEFT, padx=(20, 5))
        self.tolerance_scale = tk.Scale(control_frame, from_=0, to=255, orient=tk.HORIZONTAL, length=150,
                                        showvalue=True, variable=self.tolerance_var, command=self.on_tolerance_change)
        self.tolerance_scale.pack(side=tk.LEFT, padx=5)
        
        # 饱和度提升滑块（100%-300%）
        ttk.Label(control_frame, text="饱和度:").pack(side=tk.LEFT, padx=(20, 5))
        self.saturation_scale = tk.Scale(control_frame, from_=100, to=300, orient=tk.HORIZONTAL, length=150,
                                         showvalue=True, variable=self.saturation_var, command=self.on_saturation_change)
        self.saturation_scale.pack(side=tk.LEFT, padx=5)
        
        # 图像显示区域
        image_frame = ttk.Frame(main_frame)
        image_frame.pack(fill=tk.BOTH, expand=True)
        
        # 原图和结果图（单视图，带点击拾色）
        self.image_label = ttk.Label(image_frame)
        self.image_label.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.image_label.bind('<Button-1>', self.on_image_click)
        
        # 颜色选择面板
        color_frame = ttk.LabelFrame(image_frame, text="颜色选择", padding=10)
        color_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        
        self.color_buttons_frame = ttk.Frame(color_frame)
        self.color_buttons_frame.pack(fill=tk.BOTH, expand=True)
        
        # 选中色列表与信息（带滚动条）
        info_frame = ttk.Frame(color_frame)
        info_frame.pack(fill=tk.X, pady=(8, 0))
        self.selection_info_var = tk.StringVar(value="未选择任何颜色")
        ttk.Label(info_frame, textvariable=self.selection_info_var).pack(side=tk.LEFT)
        
        list_frame = ttk.Frame(color_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(6, 0))
        ttk.Label(list_frame, text="已选择颜色:").pack(anchor=tk.W)
        listbox_container = ttk.Frame(list_frame)
        listbox_container.pack(fill=tk.BOTH, expand=True)
        self.selected_listbox = tk.Listbox(listbox_container, height=10)
        yscroll = ttk.Scrollbar(listbox_container, orient=tk.VERTICAL, command=self.selected_listbox.yview)
        self.selected_listbox.configure(yscrollcommand=yscroll.set)
        self.selected_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        action_frame = ttk.Frame(color_frame)
        action_frame.pack(fill=tk.X, pady=(6, 0))
        ttk.Button(action_frame, text="清空选择", command=self.clear_selections).pack(side=tk.LEFT)
        
        # 状态栏
        self.status_var = tk.StringVar(value="准备就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, pady=(10, 0))
        
        # 初始化UI
        self.update_mode_ui()
        
    def update_mode_ui(self):
        """根据模式更新界面控件可用性"""
        mode = self.mode_var.get()
        if mode == 'dominant':
            self.color_spinbox.state(['!disabled'])
        else:
            self.color_spinbox.state(['disabled'])
        # 清除颜色按钮（尤其在切换到全色时）
        for widget in self.color_buttons_frame.winfo_children():
            widget.destroy()

    def on_tolerance_change(self, val):
        try:
            tol = int(float(val))
        except Exception:
            tol = self.tolerance_var.get()
        self.tool.similarity_tolerance = tol
        # 主色模式需要根据新阈值重建掩码
        if self.tool.original_image is not None and self.mode_var.get() == 'dominant' and self.tool.dominant_colors is not None:
            l1_threshold = int(self.tool.similarity_tolerance) * 3
            self.tool.color_masks = self.tool.create_color_masks(self.tool.original_image, self.tool.dominant_colors, tolerance=l1_threshold)
        self.update_image_display()
    
    def on_saturation_change(self, val):
        try:
            sat_percent = int(float(val))
        except Exception:
            sat_percent = self.saturation_var.get()
        self.tool.saturation_boost = max(1.0, sat_percent / 100.0)
        self.update_image_display()

    def select_image(self):
        """选择图像文件"""
        file_path = filedialog.askopenfilename(
            title="选择图像文件",
            filetypes=[("图像文件", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        
        if file_path:
            self.process_image_file(file_path)
    
    def select_video(self):
        """选择视频文件"""
        file_path = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.avi *.mov *.mkv")]
        )
        
        if file_path:
            self.process_video_file(file_path)
    
    def process_image_file(self, file_path):
        """处理图像文件"""
        try:
            self.status_var.set("正在处理图像...")
            self.root.update()
            
            mode = self.mode_var.get()
            num_colors = int(self.color_count_var.get())
            colors, percentages = self.tool.process_image(file_path, num_colors, mode=mode)
            
            # 界面元素
            if mode == 'dominant':
                self.create_color_buttons(colors, percentages)
            else:
                # 全色模式：不创建全部按钮，显示统计信息
                for widget in self.color_buttons_frame.winfo_children():
                    widget.destroy()
                total_unique = len(colors)
                info = ttk.Label(self.color_buttons_frame, text=f"唯一颜色数: {total_unique}\n在图像上点击拾取颜色进行着色")
                info.pack(anchor=tk.W)
            
            self.update_selected_colors_list()
            self.update_image_display()
            
            self.status_var.set("图像处理完成")
            
        except Exception as e:
            messagebox.showerror("错误", f"处理图像时出错: {str(e)}")
            self.status_var.set("处理失败")
    
    def process_video_file(self, file_path):
        """处理视频文件"""
        # 需先有已处理的图像和颜色选择
        if self.tool.original_image is None:
            messagebox.showwarning("警告", "请先处理一张图像以确定颜色选择")
            return
        mode = self.mode_var.get()
        if mode == 'dominant' and len(self.tool.selected_colors) == 0:
            messagebox.showwarning("警告", "请先选择至少一个主色")
            return
        if mode == 'all' and len(self.tool.selected_rgb_colors) == 0:
            messagebox.showwarning("警告", "请先通过点击图像选择至少一个颜色")
            return
        
        output_path = filedialog.asksaveasfilename(
            title="保存处理后的视频",
            defaultextension=".mp4",
            filetypes=[("MP4文件", "*.mp4")]
        )
        
        if output_path:
            try:
                self.status_var.set("正在处理视频...")
                self.root.update()
                
                num_colors = int(self.color_count_var.get())
                selected = list(self.tool.selected_colors) if mode == 'dominant' else list(self.tool.selected_rgb_colors)
                self.tool.process_video(file_path, output_path, selected, num_colors, mode=mode)
                
                self.status_var.set("视频处理完成")
                messagebox.showinfo("成功", "视频处理完成！")
                
            except Exception as e:
                messagebox.showerror("错误", f"处理视频时出错: {str(e)}")
                self.status_var.set("处理失败")
    
    def create_color_buttons(self, colors, percentages):
        """创建颜色选择按钮（主色模式）"""
        # 清除现有按钮
        for widget in self.color_buttons_frame.winfo_children():
            widget.destroy()
        
        self.color_buttons = []
        
        for i, (color, percentage) in enumerate(zip(colors, percentages)):
            # 创建颜色按钮框架
            button_frame = ttk.Frame(self.color_buttons_frame)
            button_frame.pack(fill=tk.X, pady=2)
            
            # 颜色显示
            color_hex = f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}"
            color_button = tk.Button(
                button_frame, 
                bg=color_hex,
                width=3,
                command=lambda idx=i: self.toggle_color(idx)
            )
            color_button.pack(side=tk.LEFT, padx=(0, 5))
            
            # 颜色信息标签
            info_label = ttk.Label(
                button_frame, 
                text=f"RGB({color[0]}, {color[1]}, {color[2]}) - {percentage:.1f}%"
            )
            info_label.pack(side=tk.LEFT)
            
            self.color_buttons.append(color_button)
    
    def toggle_color(self, color_index):
        """切换颜色选择状态（主色模式）"""
        if color_index in self.tool.selected_colors:
            self.tool.selected_colors.remove(color_index)
            self.color_buttons[color_index].config(relief=tk.RAISED)
        else:
            self.tool.selected_colors.add(color_index)
            self.color_buttons[color_index].config(relief=tk.SUNKEN)
        
        self.update_image_display()
        self.update_selected_colors_list()
    
    def on_image_click(self, event):
        """点击图像进行拾色（全色模式；主色模式下将近似到最近主色）"""
        if self.tool.original_image is None:
            return
        # 计算点击在显示图像中的坐标对应到原图坐标
        scale = self.display_scale if self.display_scale else 1.0
        x_disp, y_disp = int(event.x), int(event.y)
        x_src = int(x_disp / scale)
        y_src = int(y_disp / scale)
        h, w = self.tool.original_image.shape[:2]
        if x_src < 0 or x_src >= w or y_src < 0 or y_src >= h:
            return
        rgb = tuple(self.tool.original_image[y_src, x_src].tolist())
        mode = self.mode_var.get()
        
        if mode == 'all':
            # 切换该 RGB 是否选中
            if rgb in self.tool.selected_rgb_colors:
                self.tool.selected_rgb_colors.remove(rgb)
            else:
                self.tool.selected_rgb_colors.add(rgb)
        else:
            # 主色模式：找到最近的主色索引并切换
            if self.tool.dominant_colors is None:
                return
            colors = self.tool.dominant_colors.astype(int)
            diff = colors - np.array(rgb, dtype=int)
            dist = np.sum(np.abs(diff), axis=1)
            idx = int(np.argmin(dist))
            if idx in self.tool.selected_colors:
                self.tool.selected_colors.remove(idx)
                if hasattr(self, 'color_buttons') and idx < len(self.color_buttons):
                    self.color_buttons[idx].config(relief=tk.RAISED)
            else:
                self.tool.selected_colors.add(idx)
                if hasattr(self, 'color_buttons') and idx < len(self.color_buttons):
                    self.color_buttons[idx].config(relief=tk.SUNKEN)
        
        self.update_image_display()
        self.update_selected_colors_list()
    
    def update_selected_colors_list(self):
        """更新已选颜色列表与信息提示"""
        self.selected_listbox.delete(0, tk.END)
        mode = self.mode_var.get()
        if mode == 'dominant' and self.tool.dominant_colors is not None:
            total = len(self.tool.dominant_colors)
            sel = len(self.tool.selected_colors)
            self.selection_info_var.set(f"主色已选 {sel}/{total}")
            for idx in sorted(self.tool.selected_colors):
                color = self.tool.dominant_colors[idx]
                self.selected_listbox.insert(tk.END, f"RGB{tuple(color)}")
        elif mode == 'all' and self.tool.unique_colors is not None:
            total = len(self.tool.unique_colors)
            sel = len(self.tool.selected_rgb_colors)
            self.selection_info_var.set(f"全色已选 {sel}/{total}")
            for rgb in list(self.tool.selected_rgb_colors):
                pct = self.tool.color_to_percentage.get(tuple(rgb), None)
                if pct is not None:
                    self.selected_listbox.insert(tk.END, f"RGB{tuple(rgb)} - {pct:.3f}%")
                else:
                    self.selected_listbox.insert(tk.END, f"RGB{tuple(rgb)}")
        else:
            self.selection_info_var.set("未选择任何颜色")
    
    def update_image_display(self):
        """更新图像显示"""
        if self.tool.original_image is not None:
            mode = self.mode_var.get()
            tol = self.tolerance_var.get()
            sat = self.saturation_var.get() / 100.0
            # 应用选择性着色
            if mode == 'dominant':
                result = self.tool.apply_selective_coloring(
                    self.tool.original_image,
                    self.tool.gray_image,
                    self.tool.selected_colors,
                    self.tool.dominant_colors,
                    self.tool.color_masks,
                    mode='dominant', tolerance=tol, saturation_boost=sat
                )
            else:
                result = self.tool.apply_selective_coloring(
                    self.tool.original_image,
                    self.tool.gray_image,
                    self.tool.selected_rgb_colors,
                    None,
                    None,
                    mode='all', tolerance=tol, saturation_boost=sat
                )
            
            # 调整图像大小以适应显示
            height, width = result.shape[:2]
            max_height = 600
            if height > max_height:
                scale = max_height / height
                new_width = int(width * scale)
                display = cv2.resize(result, (new_width, max_height))
                self.display_scale = scale
            else:
                display = result
                self.display_scale = 1.0
            self.display_image_shape = display.shape
            
            # 转换为PIL图像并显示
            pil_image = Image.fromarray(display)
            photo = ImageTk.PhotoImage(pil_image)
            self.image_label.config(image=photo)
            self.image_label.image = photo
            
            self.tool.current_image = display
    
    def clear_selections(self):
        """清空所有选择"""
        self.tool.selected_colors.clear()
        self.tool.selected_rgb_colors.clear()
        if hasattr(self, 'color_buttons'):
            for i, button in enumerate(self.color_buttons):
                button.config(relief=tk.RAISED)
        self.update_selected_colors_list()
        self.update_image_display()
    
    def reset(self):
        """重置所有设置"""
        self.tool.selected_colors.clear()
        self.tool.selected_rgb_colors.clear()
        if hasattr(self, 'color_buttons'):
            for button in self.color_buttons:
                button.config(relief=tk.RAISED)
        if self.tool.original_image is not None:
            self.update_selected_colors_list()
            self.update_image_display()
    
    def save_result(self):
        """保存当前结果"""
        if self.tool.current_image is not None:
            file_path = filedialog.asksaveasfilename(
                title="保存结果图像",
                defaultextension=".png",
                filetypes=[("PNG文件", "*.png"), ("JPEG文件", "*.jpg")]
            )
            
            if file_path:
                try:
                    # 转换颜色空间并保存（原尺寸生成）
                    mode = self.mode_var.get()
                    tol = self.tolerance_var.get()
                    sat = self.saturation_var.get() / 100.0
                    if mode == 'dominant':
                        full_result = self.tool.apply_selective_coloring(
                            self.tool.original_image,
                            self.tool.gray_image,
                            self.tool.selected_colors,
                            self.tool.dominant_colors,
                            self.tool.color_masks,
                            mode='dominant', tolerance=tol, saturation_boost=sat
                        )
                    else:
                        full_result = self.tool.apply_selective_coloring(
                            self.tool.original_image,
                            self.tool.gray_image,
                            self.tool.selected_rgb_colors,
                            None,
                            None,
                            mode='all', tolerance=tol, saturation_boost=sat
                        )
                    result_bgr = cv2.cvtColor(full_result, cv2.COLOR_RGB2BGR)
                    cv2.imwrite(file_path, result_bgr)
                    messagebox.showinfo("成功", "图像保存成功！")
                except Exception as e:
                    messagebox.showerror("错误", f"保存图像时出错: {str(e)}")
        else:
            messagebox.showwarning("警告", "没有可保存的图像")
    
    def run(self):
        """运行GUI"""
        self.root.mainloop()

def main():
    """主函数"""
    print("颜色选择性着色工具")
    print("=" * 50)
    print("功能说明:")
    print("1. 自动识别图像中的主要颜色 或 提取所有唯一颜色")
    print("2. 将图像转换为灰度")
    print("3. 选择性恢复指定颜色 (支持点击图像拾取颜色)，并提升饱和度")
    print("4. 支持图像和视频处理；支持相似范围筛选")
    print("=" * 50)
    
    # 启动GUI
    app = ColorSelectorGUI()
    app.run()

if __name__ == "__main__":
    main()