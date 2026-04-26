"""
模块说明：
- 职责：Agent 主流程编排模块，负责多步骤决策与执行串联。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - 无显式顶层入口。
"""


from app.orchestrator.pipeline import AgentOrchestrator

orchestrator = AgentOrchestrator()

