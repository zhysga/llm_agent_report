import time
from fallback_llm import FallbackLLMClient

# 测试用 prompt
TEST_PROMPT = "你好，请用一句话介绍你自己。"

# 测试模型列表
MODEL_LIST = ["grok4", "doubao", "deepseek"]

if __name__ == "__main__":
    print("=== 大模型API调用测试 ===")
    llm = FallbackLLMClient(project_dir=".")
    for model_name in MODEL_LIST:
        print(f"\n--- 测试模型: {model_name} ---")
        try:
            start_time = time.time()
            # 强制只用当前模型，不回退
            llm.fallback_order = [model_name]
            text, tokens, log_probs = llm._generate_single(TEST_PROMPT, max_tokens=64)
            duration = time.time() - start_time
            print(f"响应内容: {text.strip()}")
            print(f"Token数: {len(tokens)}")
            print(f"耗时: {duration:.2f} 秒")
        except Exception as e:
            print(f"模型 {model_name} 调用失败: {e}") 