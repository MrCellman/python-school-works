def function(subject, hours = 1):
    print("====== 学习打卡 ======")
    print(f"科目：{subject}")
    print(f"时长：{hours}小时")
    print("打卡成功！")
    return hours

def check_total(total_hours, goal_hours=5):
    if total_hours >= goal_hours:
        return "恭喜你完成了学习目标！"
    else:
        return f"你还差{goal_hours - total_hours}小时才能完成学习目标。"

# api存在于.env文件中，请自行创建.env于同一目录，内容如下：
# DEEPSEEK_API_KEY=sk-真实api
from dotenv import load_dotenv
import os
from openai import OpenAI

load_dotenv()

def ai_suggestion(subject, hours, goal_hours=5):
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        return "错误：未设置 DEEPSEEK_API_KEY 环境变量（请检查 .env 文件）"

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
        timeout=30.0
    )

    prompt = f"你是一个学习规划助手。用户正在学习「{subject}」，当前累计学习了 {hours} 小时，目标为 {goal_hours} 小时。请给出简短建议。"

    try:
        # 显式声明类型，缓解 PyCharm 的流式返回警告
        resp: OpenAI.ChatCompletion = client.chat.completions.create(
            model="deepseek-chat",  # 建议改用官方标准模型名
            messages=[
                {"role": "system", "content": "你是一位温和、务实的学习顾问。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=100,
            stream=False
        )

        content = resp.choices[0].message.content
        return content.strip() if content else "AI 返回了空内容"

    except Exception as e:
        return f"API 调用失败：{e}"


if __name__ == "__main__":
    total = function("数学") + function("英语", 2)
    print(f"已学习{total}小时")

    advice = ai_suggestion("数学", total)
    print(advice)