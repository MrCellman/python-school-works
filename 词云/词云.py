"""
词云生成器 —— 支持自定义背景，可独立运行
安装依赖：pip install jieba wordcloud numpy pillow
运行：python wordcloud_demo.py

可选素材（缺了会自动兜底，不影响运行）：
  background.png  自定义背景图，同时决定词云形状和底色
  text.txt        要分析的文本
"""

import os
import math

import numpy as np
from PIL import Image, ImageDraw
import jieba
from wordcloud import WordCloud

# ==================== 配置区 ====================
BG_IMAGE    = "background.png"   # 自定义背景图（不存在则自动生成心形）
BG_COLOR    = "white"            # 没有背景图时的画布颜色
BLEND       = True               # True: 背景图铺底，词云叠加在上面
BG_FADE     = 0.55               # 背景图淡化程度，0=原图，1=全白，越大文字越清楚
TEXT_FILE   = "text.txt"  # 文本文件（不存在则用内置示例）
OUT_FILE    = "wordcloud.png"  # 输出文件
COLORMAP    = "viridis"          # 配色方案，可换 plasma / inferno / ocean / Set2 等
MAX_WORDS   = 200                # 最多显示词数
SIZE        = 1000               # 画布边长（像素）
MASK_THRESH = 200                # 背景图转形状时的灰度阈值
# ===============================================

SAMPLE_TEXT = """
人工智能正在深刻改变世界。从智能手机里的语音助手，到工厂里的机械臂，
再到医院里的影像诊断系统，人工智能技术已经渗透到生产生活的方方面面。
机器学习让计算机能够从海量数据中发现规律，深度学习则通过多层神经网络
模拟人脑的信息处理方式。自然语言处理技术使机器可以理解人类语言，
计算机视觉让机器学会观察和识别图像。大数据为人工智能提供了丰富的养料，
算力是支撑模型训练的基础设施，算法则是灵魂所在。
未来，人工智能将继续在医疗、教育、交通、金融、制造等领域发挥作用，
推动社会生产力的提升，也需要我们思考伦理、安全与隐私的边界。
"""

STOPWORDS = set("""
的 了 和 是 在 我 有 就 不 人 都 一 上 也 很 到 说 要 去 你 会 着 没有 看 好
自己 这 那 他 她 它 我们 你们 他们 以及 但是 因为 所以 如果 虽然 而且 或者
可以 能够 已经 正在 通过 进行 对于 关于 这个 那个 这些 那些 什么 怎么 为什么
""".split())


def find_font():
    """自动探测系统中可用的中文字体"""
    candidates = [
        "C:/Windows/Fonts/msyh.ttc",          # 微软雅黑
        "C:/Windows/Fonts/simhei.ttf",        # 黑体
        "C:/Windows/Fonts/simsun.ttc",        # 宋体
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def make_heart_mask(size=SIZE):
    """生成心形遮罩：白色区域不排词，黑色区域排词"""
    img = Image.new("L", (size, size), 255)
    draw = ImageDraw.Draw(img)
    cx = cy = size / 2
    scale = size / 2.9
    pts = []
    for i in range(4000):
        t = i / 4000 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * scale / 16, cy - y * scale / 16))
    draw.polygon(pts, fill=0)
    return img


def load_background():
    """返回 (遮罩数组, 背景图或None)"""
    if os.path.exists(BG_IMAGE):
        base = Image.open(BG_IMAGE).convert("RGB").resize((SIZE, SIZE))
        gray = np.array(base.convert("L"))
        mask = np.where(gray >= MASK_THRESH, 255, 0).astype(np.uint8)
        free_ratio = (mask == 0).mean()
        if not (0.03 < free_ratio < 0.97):
            print(f"[提示] 背景图可排词区域占 {free_ratio:.0%}，不适合做形状，改用心形")
            mask = np.array(make_heart_mask())
        return mask, base
    print(f"[提示] 未找到 {BG_IMAGE}，自动生成心形背景")
    return np.array(make_heart_mask()), None


def load_text():
    if os.path.exists(TEXT_FILE):
        with open(TEXT_FILE, "r", encoding="utf-8") as f:
            return f.read()
    print(f"[提示] 未找到 {TEXT_FILE}，使用内置示例文本")
    return SAMPLE_TEXT


def cut_words(text):
    """结巴分词 + 停用词过滤 + 去单字"""
    result = []
    for w in jieba.lcut(text):
        w = w.strip()
        if len(w) < 2 or w in STOPWORDS:
            continue
        if not any(c.isalnum() or "\u4e00" <= c <= "\u9fff" for c in w):
            continue
        result.append(w)
    return " ".join(result)


def main():
    words = cut_words(load_text())
    if not words:
        print("[错误] 分词后没有可用词汇")
        return

    mask, base = load_background()
    font = find_font()
    if font is None:
        print("[警告] 未找到中文字体，中文可能显示为方块")

    wc = WordCloud(
        font_path=font,
        width=SIZE, height=SIZE,
        mask=mask,
        background_color="white" if (BLEND and base is not None) else BG_COLOR,
        max_words=MAX_WORDS,
        colormap=COLORMAP,
        collocations=False,
        random_state=42,
        margin=2,
    )
    wc.generate(words)
    img = wc.to_image()

    # 把词云叠到背景图上（白色部分变透明）
    if BLEND and base is not None:
        base = Image.blend(base, Image.new("RGB", base.size, "white"), BG_FADE)
        arr = np.array(img.convert("RGB"))
        alpha = np.where(np.all(arr > 245, axis=-1), 0, 255).astype(np.uint8)
        fg = Image.fromarray(np.dstack([arr, alpha]), "RGBA")
        canvas = base.convert("RGBA")
        canvas.alpha_composite(fg)
        img = canvas.convert("RGB")

    img.save(OUT_FILE)
    print(f"[完成] 词云已保存：{os.path.abspath(OUT_FILE)}")


if __name__ == "__main__":
    main()