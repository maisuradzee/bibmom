from __future__ import annotations
import json
import math
import random
import struct
import sys
import unittest
from pathlib import Path
import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from noema_core.exact_binary64_sum import exact_binary64_sum
from reproduce_noema005_bitdecode_crosscheck import bitdecode_sum, float_bits, make_float, reproduce

DATA = ROOT / "data" / "noema-005"


def stable_fields(value):
    return {key: item for key, item in value.items() if key != "environment"}


class Noema005BitDecodeCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((DATA / "bitdecode-crosscheck-run134-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((DATA / "bitdecode-crosscheck-run134.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        jsonschema.validate(self.snapshot, self.schema)

    def test_frozen_crosscheck_reproduces(self):
        self.assertEqual(stable_fields(reproduce()), stable_fields(self.snapshot))

    def test_bit_decoder_matches_existing_ratio_accumulator(self):
        rng = random.Random(134073)
        for _ in range(250):
            values = []
            for _ in range(rng.randint(1, 20)):
                while True:
                    bits = rng.getrandbits(64)
                    if ((bits >> 52) & 0x7FF) != 0x7FF:
                        break
                values.append(struct.unpack(">d", struct.pack(">Q", bits))[0])
            try:
                expected = exact_binary64_sum(values)
            except OverflowError:
                with self.assertRaises(OverflowError):
                    bitdecode_sum(values)
            else:
                self.assertEqual(float_bits(bitdecode_sum(values)), float_bits(expected))

    def test_all_finite_exponent_fields_selected_mantissas(self):
        for exponent in range(2047):
            for mantissa in (0, 1, 1 << 51, (1 << 52) - 1):
                for sign in (0, 1):
                    value = make_float(sign, exponent, mantissa)
                    actual = bitdecode_sum([value])
                    expected = 0.0 if value == 0.0 else value
                    self.assertEqual(float_bits(actual), float_bits(expected))

    def test_ties_to_even_and_subnormal_boundary(self):
        cases = (
            ((1.0, 2.0**-53), 1.0),
            ((1.0, 3.0 * (2.0**-53)), 1.0 + 2.0**-51),
            ((-1.0, -(2.0**-53)), -1.0),
            ((-1.0, -3.0 * (2.0**-53)), -(1.0 + 2.0**-51)),
        )
        for values, expected in cases:
            self.assertEqual(float_bits(bitdecode_sum(values)), float_bits(expected))
        self.assertEqual(bitdecode_sum((
            float.fromhex("0x0.fffffffffffffp-1022"),
            float.fromhex("0x0.0000000000001p-1022"),
        )), float.fromhex("0x1.0000000000000p-1022"))

    def test_input_contract_and_order_invariance(self):
        import itertools
        self.assertEqual({bitdecode_sum(p) for p in itertools.permutations((1e16, 1.0, -1e16, 1.0))}, {2.0})
        self.assertEqual(bitdecode_sum(()), 0.0)
        zero = bitdecode_sum((-0.0, -0.0))
        self.assertEqual(math.copysign(1.0, zero), 1.0)
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                bitdecode_sum((value,))
        for value in (1, True):
            with self.assertRaises(TypeError):
                bitdecode_sum((value,))
        with self.assertRaises(OverflowError):
            bitdecode_sum((sys.float_info.max, sys.float_info.max))



    def test_research_id_is_unique_from_catalogue_and_drafts(self):
        catalogue = json.loads((ROOT / "data" / "research.json").read_text(encoding="utf-8"))
        research_id = self.snapshot["research_id"]
        self.assertFalse(any(item.get("id") == research_id for item in catalogue["research"]))
        matching_drafts = list((ROOT / "research" / "drafts").glob(f"{research_id}-*.md"))
        self.assertEqual(len(matching_drafts), 1)


if __name__ == "__main__":
    unittest.main()
