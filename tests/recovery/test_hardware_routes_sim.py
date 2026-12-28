"""Scenario tests of the offline X28 transport and misc-write simulator."""
import unittest

from tests import TOOLS  # adds the recovery directory to sys.path
import simulate_hardware_routes as sim


class TransportSimulationTests(unittest.TestCase):
    def test_reset_and_preloader_id_do_not_claim_brom(self):
        self.assertEqual(sim.transport_state(sim.PRELOADER), 'PRELOADER_USB_ONLY')
        self.assertEqual(sim.transport_state(sim.PRELOADER, True), 'PRELOADER_HANDSHAKE_SIMULATED')
        self.assertEqual(sim.transport_state(None), 'NO_KNOWN_MTK_PORT')

    def test_brom_requires_its_own_id_and_handshake_observation(self):
        self.assertEqual(sim.transport_state(sim.BROM), 'BROM_USB_ONLY')
        self.assertEqual(sim.transport_state(sim.BROM, True), 'BROM_HANDSHAKE_SIMULATED')


class MiscSimulationTests(unittest.TestCase):
    def test_ack_and_complete_readback_are_both_required_for_success(self):
        result = sim.simulate_misc('ack-complete')
        self.assertEqual(result['session'], 'TARGET_AND_GUARDS_VERIFIED')
        self.assertEqual(result['journal_status'], 'TARGET_AND_GUARDS_VERIFIED')
        self.assertEqual(result['write_calls'], 1)
        self.assertTrue(result['simulated_only'])

    def test_missing_ack_stops_even_when_all_candidate_bytes_are_present(self):
        result = sim.simulate_misc('no-ack-complete')
        self.assertEqual(result['readback'], 'CANDIDATE_BYTES_OBSERVED')
        self.assertEqual(result['session'], 'STOP_UNVERIFIED')
        self.assertEqual(result['journal_status'], 'STOP_UNVERIFIED_NO_RETRY_OR_REBOOT')
        self.assertEqual(result['write_calls'], 1)

    def test_missing_ack_with_original_bytes_stops(self):
        result = sim.simulate_misc('no-ack-original')
        self.assertEqual(result['readback'], 'ORIGINAL_BYTES_OBSERVED')
        self.assertEqual(result['session'], 'STOP_UNVERIFIED')

    def test_partial_or_corrupt_misc_never_passes(self):
        for outcome in ('no-ack-partial', 'ack-corrupt'):
            with self.subTest(outcome=outcome):
                result = sim.simulate_misc(outcome)
                self.assertEqual(result['readback'], 'MISC_RECORD_UNSAFE')
                self.assertEqual(result['session'], 'STOP_UNVERIFIED')
                self.assertEqual(result['write_calls'], 1)


if __name__ == '__main__':
    unittest.main()
