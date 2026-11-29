"""Reno congestion-control state machine, cwnd measured in MSS units.

Reference: RFC 5681 sections 3.1 and 3.2. Used by packet_sim.py and the optional
ideal ACK driver. This module only updates congestion-control state.
"""
from dataclasses import dataclass
import math


@dataclass
class Reno:
    cwnd: float = 1.0
    ssthresh: float = 16.0
    state: str = ""
    duplicate_acks: int = 0

    def __post_init__(self):
        if not math.isfinite(self.cwnd) or self.cwnd < 1:
            raise ValueError("cwnd must be finite and >= 1 MSS")
        if not math.isfinite(self.ssthresh) or self.ssthresh < 2:
            raise ValueError("ssthresh must be finite and >= 2 MSS")
        self.state = "SS" if self.cwnd < self.ssthresh else "CA"

    def on_new_ack(self, newly_acked_mss=1.0):
        if not math.isfinite(newly_acked_mss) or newly_acked_mss <= 0:
            raise ValueError("ACK must acknowledge positive new data")
        self.duplicate_acks = 0
        if self.state == "FR":
            # Classic Reno exits on an advancing ACK (unlike NewReno handling
            # of a partial ACK). Single-loss validation gets a full recovery ACK.
            self.cwnd = self.ssthresh
            self.state = "CA"
            return "RECOVERY_ACK"
        if self.cwnd < self.ssthresh:
            self.cwnd += min(newly_acked_mss, 1.0)
            self.state = "SS" if self.cwnd < self.ssthresh else "CA"
            return "SS_ACK"
        self.cwnd += 1.0 / self.cwnd
        self.state = "CA"
        return "CA_ACK"

    def on_duplicate_ack(self, flight_mss):
        if not math.isfinite(flight_mss) or flight_mss <= 0:
            raise ValueError("flight_mss must be finite and positive")
        self.duplicate_acks += 1
        if self.state == "FR":
            self.cwnd += 1
            return "EXTRA_DUPACK"
        if self.duplicate_acks == 3:
            self.ssthresh = max(flight_mss / 2, 2.0)
            self.cwnd = self.ssthresh + 3.0
            self.state = "FR"
            return "TRIPLE_DUPACK"
        return "DUPACK"

    def on_timeout(self, flight_mss, same_segment_already_timed_out=False):
        if not math.isfinite(flight_mss) or flight_mss <= 0:
            raise ValueError("flight_mss must be finite and positive")
        if not same_segment_already_timed_out:
            self.ssthresh = max(flight_mss / 2, 2.0)
        self.cwnd = 1.0
        self.duplicate_acks = 0
        self.state = "SS"
        return "TIMEOUT"
