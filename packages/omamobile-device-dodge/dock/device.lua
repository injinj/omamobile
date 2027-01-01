-- SPDX-License-Identifier: MIT
-- OnePlus 13 Hyprland settings. omamobile-shell's hypr/phone.lua loads this
-- file under pcall after the shared rules.
--
-- Docked mode: an external monitor turns omamobile-dock-mode on, the last
-- one going away turns it off.
local function omamobile_is_panel(name)
  return name and (name:match("^DSI%-") or name:match("^eDP%-"))
end
local function omamobile_externals()
  local n = 0
  for _, m in ipairs(hl.get_monitors()) do
    if not omamobile_is_panel(m.name) then n = n + 1 end
  end
  return n
end
hl.on("monitor.added", function(monitor)
  if monitor and monitor.name and not omamobile_is_panel(monitor.name) then
    hl.timer(function() hl.exec_cmd("omamobile-dock-mode on") end, { type = "oneshot", timeout = 1000 })
  end
end)
-- Removal is reported from inside the monitor's teardown: look once it returns.
hl.on("monitor.removed", function(monitor)
  if monitor and monitor.name and not omamobile_is_panel(monitor.name) then
    hl.timer(function()
      if omamobile_externals() == 0 then hl.exec_cmd("omamobile-dock-mode off") end
    end, { type = "oneshot", timeout = 1500 })
  end
end)
-- A reload (and a login while docked) puts the phone settings back.
hl.on("config.reloaded", function()
  hl.timer(function()
    if omamobile_externals() > 0 then hl.exec_cmd("omamobile-dock-mode on") end
  end, { type = "oneshot", timeout = 1000 })
end)
