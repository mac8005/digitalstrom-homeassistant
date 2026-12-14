import ast
import pathlib
import sys
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock

root = pathlib.Path(sys.argv.pop(1))
tree = ast.parse((root / "light.py").read_text())
node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "DigitalstromLight")
scope = dict(LightEntity=type("LightEntity", (), {}), DigitalstromEntity=object,
             DigitalstromOutputChannel=object, Any=object, HomeAssistantError=RuntimeError,
             ATTR_BRIGHTNESS="brightness", ATTR_COLOR_TEMP_KELVIN="color_temp_kelvin",
             ATTR_XY_COLOR="xy_color", ATTR_HS_COLOR="hs_color")
exec(compile(ast.Module(body=[node], type_ignores=[]), "light.py", "exec"), scope)
Light = scope["DigitalstromLight"]


class ZoneFallback(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.row = dict(dSUID="lamp", zoneID=3, groups=[1], outputMode=39, isPresent=False, on=True)
        self.inventory = [self.row, dict(zoneID=3, groups=[1], outputMode=0),
                          dict(zoneID=3, groups=[2], outputMode=33)]
        self.zone = NS(call_scene=AsyncMock())
        self.light = l = Light.__new__(Light)
        l.client = NS(request=AsyncMock(return_value=self.inventory))
        l.device = NS(available=False, dsuid="lamp", zone_id=3, apartment=NS(zones={3: self.zone}))
        l.registry_entry = NS(labels={"digitalstrom_zone_fallback"})
        l.dimmable = False
        l.brightness_channel = NS(last_value=0, get_value=AsyncMock(), set_value=AsyncMock())

    async def test_scene_state_and_control(self):
        l = self.light
        await l.async_update()
        self.assertTrue(l.available and l.assumed_state and l.is_on)
        await l.async_turn_off()
        self.zone.call_scene.assert_awaited_once_with(0, group_id=1)
        self.assertFalse(l.is_on)
        await l.async_turn_on()
        self.zone.call_scene.assert_awaited_with(5, group_id=1)
        self.assertTrue(l.is_on)
        self.row["on"] = False
        await l.async_update()
        self.assertFalse(l.is_on)
        l.brightness_channel.set_value.assert_not_awaited()

    async def test_normal_control_returns(self):
        l = self.light
        await l.async_update()
        l.device.available = True
        await l.async_update()
        self.assertTrue(l.available)
        self.assertFalse(l.assumed_state)
        l.brightness_channel.get_value.assert_awaited_once()
        await l.async_turn_off()
        l.brightness_channel.set_value.assert_awaited_once_with(0)
        self.zone.call_scene.assert_not_awaited()

    async def test_no_implicit_opt_in_or_dimming(self):
        l = self.light
        for labels, dimmable in [(set(), False), ({"digitalstrom_zone_fallback"}, True)]:
            l.registry_entry.labels = labels
            l.dimmable = dimmable
            await l.async_update()
            self.assertFalse(l.available)
        l.client.request.assert_not_awaited()

    async def test_refuse_changed_group_before_command(self):
        l = self.light
        await l.async_update()
        self.inventory.append(dict(self.row, dSUID="other"))
        with self.assertRaises(RuntimeError):
            await l.async_turn_on()
        self.assertFalse(l.available)
        self.zone.call_scene.assert_not_awaited()

    async def test_invalid_inventory_is_not_an_off_state(self):
        for changes in [dict(on=None), dict(zoneID=0), dict(isPresent=True), dict(groups=[2])]:
            self.inventory[0] = dict(self.row, **changes)
            await self.light.async_update()
            self.assertFalse(self.light.available)

    async def test_no_success_on_failed_command(self):
        await self.light.async_update()
        self.zone.call_scene.side_effect = RuntimeError("offline")
        with self.assertRaises(RuntimeError):
            await self.light.async_turn_off()
        self.assertTrue(self.light.is_on)


unittest.main()
