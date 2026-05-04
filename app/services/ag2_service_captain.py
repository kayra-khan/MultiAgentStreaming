import autogen
from autogen import UserProxyAgent, LLMConfig
from autogen import UserProxyAgent
from autogen.agentchat.contrib.captainagent import CaptainAgent

class AG2Service_captain:
    async def stream_chat(message: str, model: str = "gpt-4.1"):
        config_path = "config/config.json"
        # You can modify the parameters of where method to select your model
        llm_config = LLMConfig.from_json(path=config_path)

        captain_agent = CaptainAgent(
            name="captain_agent",
            code_execution_config={"use_docker": False, "work_dir": "groupchat"},
            agent_lib="config/captainagent_expert_library.json",
            tool_lib="default",
            agent_config_save_path=None,
            # If you'd like to save the created agents in nested chat for further use, specify the save directory here
            llm_config=llm_config,
        )