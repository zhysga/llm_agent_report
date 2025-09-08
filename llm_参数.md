豆包1.6大模型系列包含以下三个版本，均支持多模态输入和256K超长上下文 2 ：

1. Doubao-Seed-1.6 ：基础版本，支持自适应深度推理（可开启、关闭或自动模式），平衡性能与成本 1 。
2. doubao-seed-1-6-thinking-250615：强化版，专注数学、编程和逻辑推理能力，在复杂推理测试中表现突出，高考数学模拟可达到144分 1 2 。
base_url": "https://ark.cn-beijing.volces.com/api/v3"


3. doubao-seed-1-6-flash-250615 ：轻量版，优化低延迟响应，适用于实时交互场景（如客服系统） 1 。

 import os
from openai import OpenAI

# 请确保您已将 API Key 存储在环境变量 ARK_API_KEY 中
# 初始化Ark客户端，从环境变量中读取您的API Key
client = OpenAI(
    # 此为默认路径，您可根据业务所在地域进行配置
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    # 从环境变量中获取您的 API Key。此为默认方式，您可根据需要进行修改
    api_key=os.environ.get("ARK_API_KEY"),
)

response = client.chat.completions.create(
    # 指定您创建的方舟推理接入点 ID，此处已帮您修改为您的推理接入点 ID
    model="doubao-seed-1-6-flash-250615",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": "https://ark-project.tos-cn-beijing.ivolces.com/images/view.jpeg"
                    },
                },
                {"type": "text", "text": "这是哪里？"},
            ],
        }
    ],
)

print(response.choices[0])
 
  
deepseek-chat
deepseek-reasoner