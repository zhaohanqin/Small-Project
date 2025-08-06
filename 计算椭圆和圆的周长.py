import math


circle_circumferences={} # 圆的周长的字典
ellipse_circumferences={} # 椭圆的周长的字典
circle_count = 0  # 圆的计数器
ellipse_count = 0  # 椭圆的计数器

def meters_to_cm(length_meters):
    """将米转换为公分（厘米）"""
    return length_meters * 100


def calculate_circle_circumference(diameter_meters):
    """计算圆的周长（单位：米）"""
    global circle_circumferences, circle_count # 全局变量，用于存储圆的周长
    circle_count += 1
    circle_circumferences[f"circle_circumference_{circle_count}"] = math.pi * diameter_meters #将得到的圆的周长存储在圆的周长的字典中
    return math.pi * diameter_meters

def calculate_ellipse_circumference(major_diameter_m, minor_diameter_m):
    """
    根据长轴直径和短轴直径计算椭圆周长（单位：米）
    使用 Ramanujan 第二近似公式
    """
    global ellipse_circumferences, ellipse_count # 全局变量，用于存储椭圆的周长
    ellipse_count += 1
    a = major_diameter_m / 2  # 半长轴
    b = minor_diameter_m / 2  # 半短轴
    h = ((a - b)**2) / ((a + b)**2)
    ellipse_circumferences[f"ellipse_circumference_{ellipse_count}"] = math.pi * (a + b) * (1 + (3 * h) / (10 + math.sqrt(4 - 3 * h)))#将得到的椭圆的周长的存储在椭圆的周长的字典中
    return math.pi * (a + b) * (1 + (3 * h) / (10 + math.sqrt(4 - 3 * h)))

def Segmented_circumference(Segmented_number):
    """
    对圆或者椭圆的周长进行分段
    """
    print("请选择是对圆进行分段还是对椭圆进行分段？\n1.圆\n2.椭圆")
    choice=input("请输入你的选择：")
    if choice == "1": #选择圆的周长进行分段
        for i, (key, circumference) in enumerate(circle_circumferences.items()):
            print(f"圆{i + 1}的长度为:{meters_to_cm(circumference):.2f}公分，{key}")
        print("请选择你需要进行分段的圆的编号")
        choice_circle = input("请输入你的选择：")
        choice_circle = int(choice_circle) #得到正确的圆的编号
        circumference_m = circle_circumferences[f"circle_circumference_{choice_circle}"]
        circumference_cm = meters_to_cm(circumference_m)#将周长转换为公分单位
        segmented_circumference_cm = circumference_cm/Segmented_number # 得到分段后的每一段的长度，单位为公分。
        print(f"对于圆来说，每一段对应的角度为：{360/Segmented_number}°") # 得到分段后的角度
        return segmented_circumference_cm
    if choice == "2": #选择椭圆的周长进行分段
        for i, (key, circumference) in enumerate(ellipse_circumferences.items()):
            print(f"椭圆{i + 1}的长度为:{meters_to_cm(circumference):.2f}公分,{key}")
        print("请选择你需要进行分段的椭圆的编号")
        choice_ellipse = input("请输入你的选择：")
        choice_ellipse = int(choice_ellipse) #得到正确的椭圆的编号
        circumference_m = ellipse_circumferences[f"ellipse_circumference_{choice_ellipse}"]
        circumference_cm = meters_to_cm(circumference_m)#将周长转换为公分单位
        segmented_circumference_cm = circumference_cm/Segmented_number # 得到分段后的每一段的长度，单位为公分。
        return segmented_circumference_cm

if __name__ == "__main__":
    try:
        while True:
            choice = input("你想计算什么？输入 1 计算圆的周长，输入 2 计算椭圆的周长：")
            if choice == '1':
                d = float(input("请输入圆的直径（单位：米）："))
                if d <= 0:
                    raise ValueError("直径必须为正数。")
                c = calculate_circle_circumference(d)
                print(f"圆的周长为：{c:.6f} 米")
                print(f"圆的周长为：{meters_to_cm(c):.2f} 公分")

            elif choice == '2':
                major_d = float(input("请输入椭圆的长轴直径（单位：米）："))
                minor_d = float(input("请输入椭圆的短轴直径（单位：米）："))
                if major_d <= 0 or minor_d <= 0:
                    raise ValueError("长轴和短轴直径必须为正数。")
                c = calculate_ellipse_circumference(major_d, minor_d)
                print(f"椭圆的近似周长为：{c:.6f} 米")
                print(f"椭圆的近似周长为：{meters_to_cm(c):.6f} 公分")

            else:
                print("无效的选择。请输入 1 或 2。")
            
            print("是否需要对周长进行分段？\n1.是\n2.否")
            choice_segmented = input("请输入你的选择：")
            if choice_segmented == "1":
                Segmented_number = int(input("请输入你需要分段的段数："))
                setegmented_circumference = Segmented_circumference(Segmented_number)
                print(f"分段后的圆/椭圆的每一段的长度为：{setegmented_circumference:.5f} 公分")
                
            if choice_segmented == "2":
                continue
          
    except ValueError as e:
        print("输入错误：", e)
