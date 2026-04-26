"""
模块说明：
- 职责：核心基础设施模块，提供配置、响应封装等全局能力。
- 数据结构：
  - UTF8JSONResponse (继承 JSONResponse)，字段示例：media_type: 未显式类型
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - UTF8JSONResponse
"""


from starlette.responses import JSONResponse


class UTF8JSONResponse(JSONResponse):
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - media_type: 未显式类型
    - 参数注入：实例化参数由调用方构造并传入。
    """


    media_type = "application/json; charset=utf-8"

