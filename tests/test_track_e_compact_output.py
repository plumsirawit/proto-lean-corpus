import pytest

from lean_corpus.track_e import cold, combined, compact_output


def test_compact_decoding_preserves_exact_record_bytes():
    encoded = 'PACKED TRACK_E {"signature":"α~a~b~c~d~0"}\n'
    expected = 'TRACK_E {"signature":"α' + " " * (256 + 64 + 16 + 4) + '~"}\n'
    assert compact_output.decode_output(encoded) == expected
    assert compact_output.decode_output(encoded + 'PACKED CANDIDATE {}\n') == expected + 'CANDIDATE {}\n'


def test_compact_decoding_rejects_invalid_and_overlarge_output():
    for malformed in ('PACKED TRACK_E ~x\n', 'PACKED TRACK_E ~\n',
                      'PACKED TRACK_E {}', 'TRACK_E {}\n', 'PACKED EXTRA {}\n'):
        with pytest.raises(ValueError):
            compact_output.decode_output(malformed)
    with pytest.raises(ValueError, match="expansion exceeds limit"):
        compact_output.decode_output('PACKED TRACK_E ~a\n', record_limit=40)
    with pytest.raises(ValueError, match="expansion exceeds limit"):
        compact_output.decode_output('PACKED TRACK_E ~c\n' * 2, total_limit=30)


def test_compact_driver_preserves_full_observer_emission_sites():
    source = combined.driver(include_boundaries=True)
    packed = compact_output.driver(source)
    assert packed.count('IO.println ("PACKED " ++ tePackOutput (') == 3
    assert packed.count('private def tePackOutput') == 1
    assert packed.count('Frontend.processCommand.run') == 1
    with pytest.raises(ValueError, match="template drift"):
        compact_output.driver('fixture')


def test_compact_checker_requires_trusted_structural_driver(tmp_path):
    with pytest.raises(ValueError, match="invalid compact output observer"):
        cold.run(tmp_path, 'fixture', compact_output=True)
