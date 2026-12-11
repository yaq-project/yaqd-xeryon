__all__ = ["XeryonXLS"]

import asyncio
from ._xeryon import Xeryon, Stage, Units

from yaqd_core import HasTransformedPosition, IsHomeable, HasLimits, UsesUart, HasPosition


class XeryonXLS(HasTransformedPosition, IsHomeable, HasLimits, UsesUart):
    _kind = "xeryon-xls"

    def __init__(self, name, config, config_filepath):
        super().__init__(name, config, config_filepath)
        self.controller = Xeryon(config["serial_port"], config["baud_rate"])
        self.axis = self.controller.addAxis(Stage.XLS_1250_3N, "temp")

        self.controller.start()
        self.axis.setUnits(Units.mm)

    def _set_position(self, position):
        self.axis.setDPOS(position)

    def direct_serial_write(self, msg):
        # TODO
        ...

    async def update_state(self):
        """Continually monitor and update the current daemon state."""
        # If there is no state to monitor continuously, delete this function
        while True:
            # Perform any updates to internal state
            self._state["position"] = self.axis.getDPOS()
            self._state["status"] = self.axis.getData("STAT")  # 22 bits?
            # There must be at least one `await` in this loop
            # This one waits for something to trigger the "busy" state
            # (Setting `self._busy = True)
            # Otherwise, you can simply `await asyncio.sleep(0.01)`
            await self._busy_sig.wait()

    def close(self):
        self.controller.stop()

