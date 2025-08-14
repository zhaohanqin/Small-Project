"""
计算椭圆和圆的周长（控制台版）

功能概述：
- 计算圆的周长（输入直径，单位：米；输出：米与厘米）
- 计算椭圆的近似周长（使用 Ramanujan 第二近似公式）
- 对已计算的圆/椭圆周长进行等分分段（以厘米为单位），圆额外给出每段对应的圆心角

使用方式：
- 直接运行本脚本后，按照命令行提示依次输入
- 每次计算得到的周长会被保存到内存字典中，后续可用于“分段”功能

单位约定：
- 输入的直径单位：米（m）
- 周长的内部存储单位：米（m）
- 分段计算与部分展示会将米转换为厘米（cm）

注意事项：
- 椭圆周长没有解析式，此处使用 Ramanujan 第二近似公式，精度在多数工程应用中足够
- 分段功能需要先有至少一次圆或椭圆的周长计算结果
"""

import math


# 用于保存每次计算得到的圆的周长（单位：米）；键形如："circle_circumference_{n}"
circle_circumferences = {}  # 圆的周长的字典
# 用于保存每次计算得到的椭圆的周长（单位：米）；键形如："ellipse_circumference_{n}"
ellipse_circumferences = {}  # 椭圆的周长的字典
# 计数器用于生成上面两个字典的键，确保每次计算结果都有唯一编号
circle_count = 0  # 圆的计数器
ellipse_count = 0  # 椭圆的计数器


def meters_to_cm(length_meters):
    """将米转换为公分（厘米）。

    参数：
        length_meters (float): 长度（米）。
    返回：
        float: 长度（厘米）。
    """
    return length_meters * 100


def read_positive_float(prompt):
    """读取一个正浮点数，带重试。"""
    while True:
        user_input = input(prompt).strip()
        try:
            value = float(user_input)
            if value <= 0:
                print("输入必须为正数，请重新输入。")
                continue
            return value
        except ValueError:
            print("输入格式错误，请输入数字。")


def read_positive_int(prompt):
    """读取一个正整数，带重试。"""
    while True:
        user_input = input(prompt).strip()
        try:
            value = int(user_input)
            if value <= 0:
                print("输入必须为正整数，请重新输入。")
                continue
            return value
        except ValueError:
            print("输入格式错误，请输入整数。")


def calculate_circle_circumference(diameter_meters):
    """计算圆的周长（单位：米），并将结果保存到全局字典。

    计算公式：C = π · D
        其中 D 为直径（米）。

    参数：
        diameter_meters (float): 圆的直径（米）。应为正数。
    返回：
        float: 圆的周长（米）。
    副作用：
        - 自增全局计数器 `circle_count`
        - 将本次结果存入 `circle_circumferences`，键名形如 "circle_circumference_{n}"
    """
    global circle_circumferences, circle_count  # 全局变量，用于存储圆的周长
    circle_count += 1
    circle_circumferences[f"circle_circumference_{circle_count}"] = math.pi * diameter_meters  # 将结果存储
    return math.pi * diameter_meters


def calculate_ellipse_circumference(major_diameter_m, minor_diameter_m):
    """根据长轴直径与短轴直径计算椭圆的近似周长（单位：米），并保存结果。

    使用 Ramanujan 第二近似公式：
        设 a = 长轴半径（= major_diameter_m / 2），b = 短轴半径（= minor_diameter_m / 2）
        h = ((a - b)^2) / ((a + b)^2)
        C ≈ π · (a + b) · (1 + (3h) / (10 + sqrt(4 - 3h)))

    参数：
        major_diameter_m (float): 椭圆的长轴直径（米）。应为正数。
        minor_diameter_m (float): 椭圆的短轴直径（米）。应为正数。
    返回：
        float: 椭圆的近似周长（米）。
    副作用：
        - 自增全局计数器 `ellipse_count`
        - 将本次结果存入 `ellipse_circumferences`，键名形如 "ellipse_circumference_{n}"
    """
    global ellipse_circumferences, ellipse_count  # 全局变量，用于存储椭圆的周长
    ellipse_count += 1
    a = major_diameter_m / 2  # 半长轴（米）
    b = minor_diameter_m / 2  # 半短轴（米）
    h = ((a - b) ** 2) / ((a + b) ** 2)
    ellipse_circumferences[f"ellipse_circumference_{ellipse_count}"] = math.pi * (a + b) * (
        1 + (3 * h) / (10 + math.sqrt(4 - 3 * h))
    )  # 将结果存储
    return math.pi * (a + b) * (1 + (3 * h) / (10 + math.sqrt(4 - 3 * h)))


def segment_circumference(segmented_number):
    """对圆或椭圆的周长进行等分分段（结果单位：厘米）。

    交互流程：
        1) 选择需要分段的图形类型（圆/椭圆）
        2) 查看已保存的对应类型的周长（厘米），输入编号选择目标
        3) 按传入的分段数 `segmented_number` 计算每段长度
        4) 若为圆，额外打印每段对应的圆心角（= 360 / 段数）

    参数：
        segmented_number (int): 分段数量（正整数）。
    返回：
        float: 每段长度（厘米）。
    可能抛出的异常：
        - ValueError: 当输入无法转换为数字或分段数非法时（此异常应由调用者负责捕获）
        - KeyError: 当选择的编号在字典中不存在时
    前置条件：
        在调用本函数前，应至少完成一次对应类型（圆或椭圆）的周长计算
    """
    if segmented_number <= 0:
        print("分段的段数必须为正整数。")
        return None

    print("请选择是对圆进行分段还是对椭圆进行分段？\n1.圆\n2.椭圆\n0.返回上一级")
    choice = input("请输入你的选择：").strip()

    if choice == "0":
        return None

    if choice == "1":  # 选择圆的周长进行分段
        if not circle_circumferences:
            print("暂无圆的周长记录，请先进行圆的周长计算。")
            return None
        # 展示已保存的圆的周长（以厘米显示），并提供编号供选择
        for i, (key, circumference) in enumerate(circle_circumferences.items()):
            print(f"圆{i + 1}的长度为:{meters_to_cm(circumference):.2f}公分，{key}")
        print("请选择你需要进行分段的圆的编号")
        choice_circle_raw = input("请输入你的选择：").strip()
        try:
            choice_circle = int(choice_circle_raw)
        except ValueError:
            print("编号应为整数。")
            return None
        key = f"circle_circumference_{choice_circle}"
        if key not in circle_circumferences:
            print("编号不存在，请先进行计算或检查输入。")
            return None
        # 取出对应编号的周长（米）并转为厘米
        circumference_m = circle_circumferences[key]
        circumference_cm = meters_to_cm(circumference_m)
        # 得到分段后的每一段的长度（厘米）
        segmented_circumference_cm = circumference_cm / segmented_number
        # 对于圆，计算每段对应的圆心角（度）
        print(f"对于圆来说，每一段对应的角度为：{360 / segmented_number}°")
        return segmented_circumference_cm

    if choice == "2":  # 选择椭圆的周长进行分段
        if not ellipse_circumferences:
            print("暂无椭圆的周长记录，请先进行椭圆的周长计算。")
            return None
        # 展示已保存的椭圆的周长（以厘米显示），并提供编号供选择
        for i, (key, circumference) in enumerate(ellipse_circumferences.items()):
            print(f"椭圆{i + 1}的长度为:{meters_to_cm(circumference):.2f}公分,{key}")
        print("请选择你需要进行分段的椭圆的编号")
        choice_ellipse_raw = input("请输入你的选择：").strip()
        try:
            choice_ellipse = int(choice_ellipse_raw)
        except ValueError:
            print("编号应为整数。")
            return None
        key = f"ellipse_circumference_{choice_ellipse}"
        if key not in ellipse_circumferences:
            print("编号不存在，请先进行计算或检查输入。")
            return None
        # 取出对应编号的周长（米）并转为厘米
        circumference_m = ellipse_circumferences[key]
        circumference_cm = meters_to_cm(circumference_m)
        # 得到分段后的每一段的长度（厘米）
        segmented_circumference_cm = circumference_cm / segmented_number
        return segmented_circumference_cm

    print("无效的选择。")
    return None


if __name__ == "__main__":
    while True:
        # 主菜单：选择要计算的图形类型
        print("你想计算什么？\n1. 计算圆的周长\n2. 计算椭圆的周长\n0. 退出")
        choice = input("请输入你的选择：").strip()

        if choice == '0':
            print("已退出。")
            break

        try:
            if choice == '1':
                # 输入圆的直径（米）并校验
                d = read_positive_float("请输入圆的直径（单位：米）：")
                # 计算与展示结果
                c = calculate_circle_circumference(d)
                print(f"圆的周长为：{c:.6f} 米")
                print(f"圆的周长为：{meters_to_cm(c):.2f} 公分")

            elif choice == '2':
                # 输入椭圆的长轴与短轴直径（米）并校验
                major_d = read_positive_float("请输入椭圆的长轴直径（单位：米）：")
                minor_d = read_positive_float("请输入椭圆的短轴直径（单位：米）：")
                # 计算与展示结果（近似值）
                c = calculate_ellipse_circumference(major_d, minor_d)
                print(f"椭圆的近似周长为：{c:.6f} 米")
                print(f"椭圆的近似周长为：{meters_to_cm(c):.2f} 公分")

            else:
                # 非法选择时给出提示
                print("无效的选择。请输入 0、1 或 2。")
                continue

            # 可选步骤：是否进行周长分段
            print("是否需要对周长进行分段？\n1.是\n2.否\n0.返回主菜单")
            choice_segmented = input("请输入你的选择：").strip()
            if choice_segmented == "1":
                segmented_number = read_positive_int("请输入你需要分段的段数：")
                setegmented_circumference = segment_circumference(segmented_number)
                if setegmented_circumference is not None:
                    print(f"分段后的圆/椭圆的每一段的长度为：{setegmented_circumference:.5f} 公分")

            # 选择 2 或 0 均继续下一轮主菜单
            continue

        except Exception as e:
            # 输入类型/数值不合法时的统一兜底提示，但不中断程序
            print("输入错误：", e)
            continue
