"""lif_monitor.py — PyUVM Passive Monitor for LIF Core Tile."""

import cocotb
from cocotb.triggers import RisingEdge, ReadOnly
from pyuvm import uvm_monitor, uvm_analysis_port
from hw_verification.vip.lif.lif_seq_item import NeuronSpikeSeqItem


class LifTileMonitor(uvm_monitor):
    """Pair the sampled inputs with settled post-edge neuron state."""

    def build_phase(self):
        super().build_phase()
        self.dut = cocotb.top
        self.ap = uvm_analysis_port("ap", self)

    async def run_phase(self):
        while True:
            await RisingEdge(self.dut.clk)
            dut = self.dut
            item = NeuronSpikeSeqItem(name="mon_cycle")
            item.reset = not int(dut.rst_n.value)
            if not item.reset:
                item.inputs = dict(
                    axon_spikes=int(dut.axon_spikes_in.value),
                    spike_in_valid=bool(dut.spike_in_valid.value),
                    timestep_tick=bool(dut.timestep_tick.value),
                    cfg_we=bool(dut.cfg_we.value),
                    cfg_addr=int(dut.cfg_addr.value),
                    cfg_wdata=dut.cfg_wdata.value.to_signed(),
                )
                item.threshold = dut.v_threshold.value.to_signed()
                item.rest = dut.v_rest.value.to_signed()
            await ReadOnly()
            item.spike_mask = int(dut.neuron_spikes_out.value)
            item.refractory_mask = int(dut.in_refractory_bus.value)
            item.membranes = [
                dut.gen_lif_neurons[n].u_neuron.v_mem.value.to_signed() for n in range(8)
            ]
            self.ap.write(item)
