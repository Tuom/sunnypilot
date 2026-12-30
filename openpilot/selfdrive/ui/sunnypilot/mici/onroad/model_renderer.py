"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
import raylib_nb as rl
from openpilot.common.filter_simple import FirstOrderFilter
from openpilot.selfdrive.ui.ui_state import ui_state, UIStatus
from openpilot.selfdrive.ui.sunnypilot.onroad.blendful import BlendfulRenderer
from openpilot.selfdrive.ui.sunnypilot.onroad.rainbow_path import RainbowPath
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.lib.polygon import Gradient

EPS_INACTIVE_BORDER_COLOR = rl.Color(255, 115, 0, 255)
EPS_INACTIVE_BORDER_WIDTH = 8
EPS_INACTIVE_PATH_GRADIENT = Gradient(
  start=(0.0, 1.0),
  end=(0.0, 0.0),
  colors=[rl.Color(255, 115, 0, 220), rl.Color(255, 115, 0, 140), rl.Color(255, 115, 0, 0)],
  stops=[0.0, 0.5, 1.0],
)

LANE_LINE_COLORS_SP = {
  UIStatus.LAT_ONLY: rl.Color(0, 255, 64, 255),
  UIStatus.LONG_ONLY: rl.Color(0, 255, 64, 255),
}


class ModelRendererSP:
  def __init__(self):
    self.rainbow_path = RainbowPath()
    self.blendful = BlendfulRenderer(rect_relative=True)
    self._eps_inactive_filter = FirstOrderFilter(0.0, 0.05, 1 / gui_app.target_fps)

  def update_eps_inactive(self) -> float:
    # steering is requested, but the EPS doesn't follow it, e.g. after the driver overrode it
    sm = ui_state.sm
    return self._eps_inactive_filter.update(sm['carControl'].latActive and sm['carStateSP'].epsInactive)

  def draw_eps_inactive_border(self, rect: rl.Rectangle) -> None:
    # the path is often hidden by alerts or out of view in turns, the border is always visible
    alpha = self._eps_inactive_filter.x
    if alpha < 1e-2:
      return
    c = EPS_INACTIVE_BORDER_COLOR
    inset = EPS_INACTIVE_BORDER_WIDTH  # raylib draws the line outside of the rectangle
    inner = rl.Rectangle(rect.x + inset, rect.y + inset, rect.width - 2 * inset, rect.height - 2 * inset)
    rl.draw_rectangle_rounded_lines_ex(inner, 0.2, 10, EPS_INACTIVE_BORDER_WIDTH, rl.Color(c.r, c.g, c.b, round(c.a * alpha)))
