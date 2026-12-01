import hashlib
import json
from pathlib import Path

import pytest
from PIL import Image

from app.evaluation import (
    EvaluationDatasetError,
    EvaluationManifest,
    evaluate_dataset,
    load_evaluation_dataset,
    main,
)
from app.models.orchestrator import PipelineOrchestrator

_REPO = Path(__file__).resolve().parents[1]


def _write_image(path: Path, color: tuple[int, int, int]) -> str:
    Image.new("RGB", (32, 48), color).save(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _manifest(cases, **dataset_overrides):
    dataset = {
        "name": "authorized-private-smoke",
        "version": "1",
        "rights_basis": "self_owned",
        "evaluation_use_approved": True,
        "contains_personal_data": False,
        "retention_policy": "Delete source images after the evaluation cycle.",
    }
    dataset.update(dataset_overrides)
    return {
        "schema_version": 2,
        "dataset": dataset,
        "thresholds": {
            "min_cases": 2,
            "min_case_part_recall": 0.5,
            "min_macro_part_f1": 0.6,
            "min_case_pass_rate": 0.8,
            "min_flare_accuracy": 0.8,
            "min_color_top3_accuracy": 0.8,
            "min_pattern_valid_rate": 1.0,
            "min_parade_export_rate": 1.0,
        },
        "cases": cases,
    }


def _rights(**overrides):
    rights = {
        "copyright_basis": "self_owned",
        "author_or_rightsholder": "fixture-owner",
        "source_url": None,
        "license_identifier": None,
        "license_url": None,
        "permission_reference": "fixture-owner-attestation",
        "verified_on": "2026-09-05",
        "depicts_identifiable_person": False,
        "subject_authorization": "not_applicable",
        "evaluation_use_approved": True,
        "redistribution_allowed": False,
    }
    rights.update(overrides)
    return rights


def _case(
    case_id,
    filename,
    digest,
    parts,
    *,
    flare=None,
    colors=None,
    tags=None,
    rights=None,
):
    return {
        "id": case_id,
        "file": filename,
        "sha256": digest,
        "rights": rights or _rights(),
        "tags": tags or ["test-fixture"],
        "expected": {
            "parts": parts,
            "flare": flare,
            "dominant_colors": colors or [],
        },
    }


def _rounds(peak):
    return [{"row": i, "stitches": 6 * i, "increase": 6 if i > 1 else 0, "decrease": 0}
            for i in range(1, peak // 6 + 1)]


def _valid_result(parts, colors, *, flare):
    parts = list(dict.fromkeys([*parts, *(["裙子"] if flare else [])]))
    structure_parts = [{"name": name} for name in parts]
    return {
        "analysis": {"parts": parts, "recommended_colors": colors},
        "structure": {"parts": structure_parts},
        "params": {
            "parts": [{
                "name": name,
                # 与真实生成器一致：除腰部环起的裙子外均以魔法环起针
                # （F-13）；裙子为环形起针，Parade 无法忠实导出（F-10）。
                "magic_ring": name != "裙子",
                # 头部、身体达到可钩性下限（真实图解最小约 24 针）
                "rounds": _rounds(24 if name in ("头部", "身体") else 6),
            } for name in parts]
        },
    }


def test_example_manifest_uses_current_rights_schema():
    payload = json.loads(
        (_REPO / "docs" / "eval_manifest.example.json").read_text(encoding="utf-8")
    )
    manifest = EvaluationManifest.model_validate(payload)

    assert manifest.schema_version == 2
    assert manifest.thresholds.min_parade_export_rate == 1.0
    assert manifest.cases[0].rights.subject_authorization == "documented_consent"


def test_evaluation_aggregates_frozen_cases(tmp_path):
    blue_hash = _write_image(tmp_path / "blue.png", (0, 120, 215))
    red_hash = _write_image(tmp_path / "red.png", (220, 50, 50))
    cases = [
        _case("blue-doll", "blue.png", blue_hash, ["头部", "身体"], flare=False, colors=["蓝色"]),
        _case(
            "red-skirt",
            "red.png",
            red_hash,
            ["头部", "身体", "裙子"],
            flare=True,
            colors=["暗红色"],
        ),
    ]
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(_manifest(cases), ensure_ascii=False), encoding="utf-8"
    )

    def runner(image):
        if image.getpixel((0, 0))[2] > image.getpixel((0, 0))[0]:
            return _valid_result(["头部", "身体"], ["蓝色"], flare=False)
        return _valid_result(["头部", "身体", "裙子"], ["暗红色"], flare=True)

    report = evaluate_dataset(tmp_path, runner=runner)
    assert report["evaluator"]["network_images_sent"] is False
    # 带裙案例（red-skirt）含环形起针的裙子，Parade 无法忠实导出（F-10）。
    # 策略 v3 把它登记为导出器声明不支持的构造：严格完整率降为 0.5，但不计为
    # 导出失败；其余内容仍须完整翻译。
    assert {k: v for k, v in report["summary"].items() if k != "review_hint_metrics"} == {
        "cases": 2,
        "tag_counts": {"test-fixture": 2},
        "pipeline_errors": 0,
        "macro_part_f1": 1.0,
        "case_pass_rate": 1.0,
        "flare_labeled_cases": 2,
        "flare_accuracy": 1.0,
        "color_labeled_cases": 2,
        "color_top3_accuracy": 1.0,
        "pattern_valid_rate": 1.0,
        "crochetable_rate": 1.0,
        "parade_export_rate": 1.0,
        "parade_complete_rate": 0.5,
        "parade_syntax_rate": 1.0,
        "passed": True,
    }
    assert all(metric["unavailable_cases"] == 2
               for metric in report["summary"]["review_hint_metrics"].values())
    by_id = {case["id"]: case for case in report["cases"]}
    assert by_id["blue-doll"]["passed"] and by_id["blue-doll"]["parade_complete"]
    skirt = by_id["red-skirt"]
    assert skirt["passed"] and skirt["parade_export_ok"] and not skirt["parade_complete"]
    assert skirt["parade_export"]["unsupported_constructions"] == [
        {"part": "裙子", "construction": "ring_start"}]
    assert skirt["parade_export"]["failures"] == []
    assert report["report_schema_version"] == 6
    assert report["cases"][0]["rights"]["copyright_basis"] == "self_owned"


def test_hash_mismatch_stops_before_pipeline(tmp_path):
    _write_image(tmp_path / "photo.png", (255, 255, 255))
    case = _case("changed", "photo.png", "0" * 64, ["头部"])
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(_manifest([case]), ensure_ascii=False), encoding="utf-8"
    )
    with pytest.raises(EvaluationDatasetError, match="sha256 mismatch"):
        load_evaluation_dataset(tmp_path)


def test_corrupt_image_is_a_dataset_error(tmp_path):
    image_path = tmp_path / "broken.png"
    image_path.write_bytes(b"not-an-image")
    digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
    case = _case("broken-image", "broken.png", digest, ["头部"])
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(_manifest([case]), ensure_ascii=False), encoding="utf-8"
    )
    with pytest.raises(EvaluationDatasetError, match="unable to decode image"):
        load_evaluation_dataset(tmp_path)


@pytest.mark.parametrize(
    "mutation, message",
    [
        (lambda payload: payload["dataset"].update(evaluation_use_approved=False),
         "evaluation_use_approved"),
        (lambda payload: payload["cases"][0].update(file="../outside.png"),
         "relative path"),
        (lambda payload: payload["cases"][0].update(file="photo.webp"),
         "unsupported image suffix"),
        (lambda payload: payload["cases"][0]["expected"].update(parts=["双手"]),
         "unknown canonical parts"),
        (lambda payload: payload["cases"][0]["rights"].update(
            depicts_identifiable_person=True,
            subject_authorization="not_applicable",
        ), "identifiable people require"),
        (lambda payload: payload["cases"][0]["rights"].update(
            copyright_basis="open_license",
            permission_reference=None,
        ), "open-license and public-domain images require"),
        (lambda payload: payload["cases"][0]["rights"].update(
            evaluation_use_approved=False,
        ), "evaluation_use_approved"),
    ],
)
def test_manifest_rejects_unsafe_or_ambiguous_contract(tmp_path, mutation, message):
    digest = _write_image(tmp_path / "photo.png", (255, 255, 255))
    payload = _manifest([_case("case-1", "photo.png", digest, ["头部"])])
    mutation(payload)
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )
    with pytest.raises(EvaluationDatasetError, match=message):
        load_evaluation_dataset(tmp_path)


def test_pipeline_error_is_reported_and_fails_gate(tmp_path):
    digest = _write_image(tmp_path / "photo.png", (255, 255, 255))
    case = _case("broken", "photo.png", digest, ["头部"], colors=["白色"])
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(_manifest([case]), ensure_ascii=False), encoding="utf-8"
    )

    def broken_runner(_image):
        raise RuntimeError("controlled failure")

    report = evaluate_dataset(tmp_path, runner=broken_runner)
    assert report["summary"]["pipeline_errors"] == 1
    assert report["summary"]["passed"] is False
    assert report["cases"][0]["error"] == {
        "type": "RuntimeError",
        "message": "controlled failure",
    }


def test_dataset_rights_basis_must_match_per_case_evidence(tmp_path):
    digest = _write_image(tmp_path / "photo.png", (255, 255, 255))
    licensed = _rights(
        copyright_basis="open_license",
        author_or_rightsholder="Example Creator",
        source_url="https://example.test/photo",
        license_identifier="CC-BY-4.0",
        license_url="https://creativecommons.org/licenses/by/4.0/",
        permission_reference=None,
    )
    payload = _manifest(
        [_case("licensed", "photo.png", digest, ["头部"], rights=licensed)]
    )
    with pytest.raises(EvaluationDatasetError, match="dataset rights_basis"):
        (tmp_path / "eval_manifest.json").write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
        load_evaluation_dataset(tmp_path)

    payload["dataset"]["rights_basis"] = "licensed"
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )
    _root, manifest, _prepared = load_evaluation_dataset(tmp_path)
    assert manifest.cases[0].rights.license_identifier == "CC-BY-4.0"


def test_manifest_schema_v1_cannot_serve_as_g3_evidence(tmp_path):
    digest = _write_image(tmp_path / "legacy.png", (255, 255, 255))
    payload = _manifest([_case("legacy", "legacy.png", digest, ["头部"])])
    payload["schema_version"] = 1
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )

    with pytest.raises(EvaluationDatasetError, match="schema_version"):
        load_evaluation_dataset(tmp_path)


def test_identifiable_subject_requires_dataset_personal_data_flag(tmp_path):
    digest = _write_image(tmp_path / "person.png", (255, 255, 255))
    rights = _rights(
        depicts_identifiable_person=True,
        subject_authorization="self",
    )
    payload = _manifest(
        [_case("person", "person.png", digest, ["头部"], rights=rights)]
    )
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )

    with pytest.raises(EvaluationDatasetError, match="declare personal data"):
        load_evaluation_dataset(tmp_path)


def test_parade_export_failure_blocks_case_and_release_gate(tmp_path, monkeypatch):
    digest = _write_image(tmp_path / "photo.png", (255, 255, 255))
    case = _case("not-exportable", "photo.png", digest, ["头部"])
    payload = _manifest([case])
    payload["thresholds"]["min_cases"] = 1
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )

    monkeypatch.setattr(
        "app.utils.parade_export.export_parade_report",
        lambda _result: (_ for _ in ()).throw(ValueError("unsupported round")),
    )
    report = evaluate_dataset(
        tmp_path,
        runner=lambda _image: _valid_result(["头部"], ["白色"], flare=False),
    )

    assert report["summary"]["pattern_valid_rate"] == 1.0
    assert report["summary"]["parade_export_rate"] == 0.0
    assert report["summary"]["passed"] is False
    assert report["cases"][0]["parade_export_ok"] is False
    assert report["cases"][0]["passed"] is False


def test_default_evaluator_runs_complete_local_pipeline(tmp_path):
    digest = _write_image(tmp_path / "photo.png", (245, 245, 245))
    case = _case("local-pipeline", "photo.png", digest, ["头部", "身体", "手臂", "腿部"])
    payload = _manifest([case])
    payload["thresholds"]["min_cases"] = 1
    (tmp_path / "eval_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )

    report = evaluate_dataset(tmp_path)
    assert report["evaluator"]["mode"] == "local_vision"
    assert report["evaluator"]["network_images_sent"] is False
    assert report["summary"]["pipeline_errors"] == 0
    assert report["summary"]["pattern_valid_rate"] == 1.0
    assert report["cases"][0]["error"] is None


def test_cli_exit_code_reflects_quality_gate(tmp_path, monkeypatch):
    report = {"summary": {"cases": 1, "macro_part_f1": 0.0, "case_pass_rate": 0.0,
                          "passed": False}}
    monkeypatch.setattr("app.evaluation.evaluate_dataset", lambda _dataset, **_kwargs: report)
    output = tmp_path / "report.json"
    assert main(["--dataset", "unused", "--out", str(output)]) == 2
    assert json.loads(output.read_text(encoding="utf-8")) == report
    assert main(["--dataset", "unused", "--out", str(output), "--allow-fail"]) == 0


def test_file_replaced_during_evaluation_is_never_scored(tmp_path, monkeypatch):
    import json as _json

    from app import evaluation as _evaluation

    blue_hash = _write_image(tmp_path / "blue.png", (0, 120, 215))
    red_hash = _write_image(tmp_path / "red.png", (220, 50, 50))
    red_bytes = (tmp_path / "red.png").read_bytes()
    cases = [
        _case("blue-doll", "blue.png", blue_hash, ["头部"], flare=False, colors=[]),
        _case("red-doll", "red.png", red_hash, ["头部"], flare=False, colors=[]),
    ]
    (tmp_path / "eval_manifest.json").write_text(
        _json.dumps(_manifest(cases), ensure_ascii=False), encoding="utf-8")

    real_load = _evaluation.load_image_file

    def load_and_swap(path):
        image = real_load(path)
        # 模拟数据集载入与逐例评测之间，另一个进程替换了冻结的源图。
        if path.name == "blue.png":
            (tmp_path / "blue.png").write_bytes(red_bytes)
        return image

    monkeypatch.setattr(_evaluation, "load_image_file", load_and_swap)
    report = evaluate_dataset(
        tmp_path,
        runner=lambda _image: _valid_result(["头部"], ["蓝色"], flare=False))
    blue = next(c for c in report["cases"] if c["id"] == "blue-doll")
    red = next(c for c in report["cases"] if c["id"] == "red-doll")
    assert blue["passed"] is False
    assert "changed during evaluation" in blue["error"]["message"]
    assert red["passed"] is True


def test_scored_pixels_and_hash_use_same_bytes_when_path_changes(tmp_path, monkeypatch):
    from app import evaluation

    blue_hash = _write_image(tmp_path / "blue.png", (0, 120, 215))
    red_hash = _write_image(tmp_path / "red.png", (220, 50, 50))
    red_bytes = (tmp_path / "red.png").read_bytes()
    cases = [
        _case("blue", "blue.png", blue_hash, ["头部"]),
        _case("red", "red.png", red_hash, ["头部"]),
    ]
    (tmp_path / "eval_manifest.json").write_text(json.dumps(_manifest(cases)), encoding="utf-8")
    real_decode = evaluation.load_image_bytes
    observed = []

    def swap_then_decode(data):
        # Replace the path after the checked bytes have been read, before decode.
        (tmp_path / "blue.png").write_bytes(red_bytes)
        return real_decode(data)

    def score(image):
        observed.append(image.getpixel((0, 0)))
        return _valid_result(["头部"], [], flare=False)

    monkeypatch.setattr(evaluation, "load_image_bytes", swap_then_decode)
    report = evaluate_dataset(tmp_path, runner=score)
    assert observed == [(0, 120, 215), (220, 50, 50)]
    assert report["cases"][0]["sha256"] == blue_hash
    assert report["summary"]["passed"]


def test_partial_parade_export_fails_gate_despite_valid_syntax(tmp_path):
    digest = _write_image(tmp_path / "photo.png", (255, 255, 255))
    case = _case("partial-export", "photo.png", digest, ["头部"])
    payload = _manifest([case])
    payload["thresholds"]["min_cases"] = 1
    (tmp_path / "eval_manifest.json").write_text(json.dumps(payload), encoding="utf-8")
    result = _valid_result(["头部"], ["白色"], flare=False)
    result["params"]["parts"][0]["rounds"] = [
        {"row": 1, "stitches": 6},
        {"row": 2, "stitches": 7, "increase": 2, "decrease": 1},
        {"row": 3, "stitches": 7},
    ]
    report = evaluate_dataset(tmp_path, runner=lambda _image: result)
    assert report["summary"]["pattern_valid_rate"] == 1.0
    assert report["summary"]["parade_syntax_rate"] == 1.0
    assert report["summary"]["parade_export_rate"] == 0.0
    assert report["summary"]["passed"] is False
    details = report["cases"][0]["parade_export"]
    assert details["exported_rounds"] == 1
    assert details["requested_rounds"] == 3


def test_release_rejects_duplicate_content_and_missing_labels(tmp_path):
    cases = []
    for i in range(30):
        name = f"case-{i}.png"
        digest = _write_image(tmp_path / name, (0, 120, 215))
        cases.append(_case(f"case-{i}", name, digest, ["头部"]))
    (tmp_path / "eval_manifest.json").write_text(json.dumps(_manifest(cases)), encoding="utf-8")
    report = evaluate_dataset(tmp_path, release=True,
                              runner=lambda _: _valid_result(["头部"], ["蓝色"], flare=False))
    assert report["summary"]["passed"]
    readiness = report["release_readiness"]
    assert not readiness["automated_passed"]
    assert readiness["unique_image_hashes"] == 1
    assert any("duplicate" in reason for reason in readiness["blocking_reasons"])
    assert any("labels" in reason for reason in readiness["blocking_reasons"])
    assert any("scene" in reason for reason in readiness["blocking_reasons"])


def test_release_floors_count_declared_ring_starts_separately(tmp_path):
    """发布级门槛正确应用，F-10 的环形起针单独统计。

    发布策略要求同时覆盖有裙/无裙（各≥5 例），而独立裙筒以环形起针，Parade
    无法忠实导出（complete=False，F-10）。策略 v2 因此在逻辑上无法达标；策略 v3
    把它登记为导出器声明不支持的构造：严格完整率如实报告 0.5，门槛使用“其余
    内容完整翻译”的比例。除此之外各项满分时，自动检查可以通过，但发布批准仍
    需人工复核和实体试钩（见 docs/evaluation.md）。
    """
    tags = ["full-body", "half-body", "occluded", "plain-background", "complex-background", "low-contrast"]
    cases = []
    for i in range(30):
        name = f"case-{i}.png"
        digest = _write_image(tmp_path / name, (i, 120, 215))
        cases.append(_case(f"case-{i}", name, digest, ["头部"] + (["裙子"] if i % 2 else []),
                           flare=bool(i % 2),
                           colors=["蓝色"], tags=[tags[i % len(tags)]]))
    manifest = _manifest(cases)
    manifest["thresholds"] = {key: (1 if key == "min_cases" else 0)
                              for key in manifest["thresholds"]}
    (tmp_path / "eval_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    report = evaluate_dataset(tmp_path, release=True, runner=lambda image: _valid_result(
        ["头部"], ["蓝色"], flare=bool(image.getpixel((0, 0))[0] % 2)))
    assert report["thresholds"]["min_cases"] == 30
    assert report["thresholds"]["min_case_part_recall"] == 0.5
    assert report["thresholds"]["min_crochetable_rate"] == 1.0
    # 裙件 Parade 严格完整率 0.5；声明的环形起针之外全部完整翻译。
    assert report["summary"]["parade_complete_rate"] == 0.5
    assert report["summary"]["parade_export_rate"] == 1.0
    assert report["summary"]["parade_syntax_rate"] == 1.0
    assert report["summary"]["crochetable_rate"] == 1.0
    assert report["summary"]["flare_accuracy"] == 1.0
    assert report["summary"]["macro_part_f1"] == 1.0
    assert report["release_readiness"]["policy_version"] == 3
    assert report["release_readiness"]["automated_passed"], report["release_readiness"]["blocking_reasons"]
    assert not report["release_readiness"]["release_approved"]
    assert report["release_readiness"]["manual_checks_required"]
    assert report["evaluator"]["mode"] == "custom_runner"


def test_release_cli_cannot_bypass_failure_with_allow_fail(monkeypatch, capsys):
    import app.evaluation as evaluation

    def evaluate(path, *, release=False):
        assert release
        return {"summary": {"cases": 30, "macro_part_f1": 1, "case_pass_rate": 1, "passed": True},
                "release_readiness": {"automated_passed": False, "blocking_reasons": ["duplicate images"]}}

    monkeypatch.setattr(evaluation, "evaluate_dataset", evaluate)
    assert main(["--dataset", "unused", "--release", "--allow-fail"]) == 2
    assert "duplicate images" in capsys.readouterr().err


def test_release_rejects_fixed_template_with_zero_exact_matches(tmp_path):
    tags = ["full-body", "close-up", "seated", "plain-background", "complex-background", "low-contrast"]
    actual = ["头部", "身体", "手臂", "腿部"]
    cases = []
    for i in range(30):
        name = f"{i}.png"
        digest = _write_image(tmp_path / name, (i, 100, 200))
        cases.append(_case(str(i), name, digest, actual + ["耳朵", "尾巴"],
                           flare=i == 0, colors=["蓝色"], tags=[tags[i % 6]]))
    (tmp_path / "eval_manifest.json").write_text(json.dumps(_manifest(cases)), encoding="utf-8")
    report = evaluate_dataset(tmp_path, release=True,
                              runner=lambda _: _valid_result(actual, ["蓝色"], flare=False))
    assert report["summary"]["case_pass_rate"] > 0.9
    readiness = report["release_readiness"]
    assert not readiness["automated_passed"]
    assert readiness["quality_metrics"]["delivered_parts_exact_rate"] == 0
    assert readiness["quality_metrics"]["part_recall"]["耳朵"] == 0
    assert readiness["quality_metrics"]["flare_class_recall"]["true"] == 0
    assert any("baseline" in r for r in readiness["blocking_reasons"])


@pytest.mark.parametrize("mismatch", ["missing_part", "quantity"])
def test_evaluation_checks_delivered_parts_and_counts(tmp_path, mismatch):
    digest = _write_image(tmp_path / "one.png", (1, 2, 3))
    case = _case("one", "one.png", digest, ["头部", "身体"], flare=False, colors=["蓝色"])
    (tmp_path / "eval_manifest.json").write_text(json.dumps(_manifest([case])), encoding="utf-8")
    result = _valid_result(["头部", "身体"], ["蓝色"], flare=False)
    if mismatch == "missing_part":
        result["params"]["parts"].pop()
    else:
        result["structure"]["parts"][0]["count"] = 2
    report = evaluate_dataset(tmp_path, runner=lambda _: result)
    assert not report["cases"][0]["delivery_consistent"]
    assert not report["cases"][0]["passed"]
    if mismatch == "missing_part":
        assert report["cases"][0]["part_recall"] == 0.5


@pytest.mark.parametrize("quantity", [True, 0, 21, 1.5])
def test_evaluation_rejects_invalid_structure_quantities(tmp_path, quantity):
    digest = _write_image(tmp_path / "one.png", (1, 2, 3))
    case = _case("one", "one.png", digest, ["头部"], flare=False, colors=["蓝色"])
    (tmp_path / "eval_manifest.json").write_text(json.dumps(_manifest([case])), encoding="utf-8")
    result = _valid_result(["头部"], ["蓝色"], flare=False)
    result["structure"]["parts"][0]["count"] = quantity
    report = evaluate_dataset(tmp_path, runner=lambda _: result)
    assert not report["cases"][0]["passed"]
    assert report["cases"][0]["error"] is not None


@pytest.mark.parametrize("kind", ["onepiece", "sphere"])
def test_evaluation_expands_only_real_onepiece_parts(tmp_path, kind):
    from app.models.parts import _ONE_PIECE_NAME

    digest = _write_image(tmp_path / "one.png", (1, 2, 3))
    case = _case("one", "one.png", digest, ["头部", "身体"], flare=False, colors=["蓝色"])
    (tmp_path / "eval_manifest.json").write_text(json.dumps(_manifest([case])), encoding="utf-8")
    result = _valid_result(["头部", "身体"], ["蓝色"], flare=False)
    for part in result["structure"]["parts"]:
        part["count"] = "2"  # Legacy integer strings use the same contract as pattern counts.
    merged = result["params"]["parts"][0]
    merged.update(name=_ONE_PIECE_NAME, type=kind, quantity=2)
    result["params"]["parts"] = [merged]
    case_report = evaluate_dataset(tmp_path, runner=lambda _: result)["cases"][0]
    if kind == "onepiece":
        assert case_report["delivery_consistent"]
        assert case_report["part_f1"] == 1
        assert case_report["passed"]
    else:
        assert not case_report["passed"]


def _single_case(tmp_path, parts, *, flare=False):
    digest = _write_image(tmp_path / "one.png", (10, 20, 30))
    payload = _manifest([_case("one", "one.png", digest, parts, flare=flare, colors=["蓝色"])])
    payload["thresholds"]["min_cases"] = 1
    (tmp_path / "eval_manifest.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def test_degenerate_geometry_fails_case_without_hiding_other_metrics(tmp_path):
    _single_case(tmp_path, ["头部", "身体"])
    result = _valid_result(["头部", "身体"], ["蓝色"], flare=False)
    result["params"]["parts"][0]["rounds"] = _rounds(12)
    report = evaluate_dataset(tmp_path, runner=lambda _image: result)
    case = report["cases"][0]
    assert case["error"] is None and case["pattern_valid"] and case["part_f1"] == 1.0
    assert case["crochetable"] is False and not case["passed"]
    assert [(f["part"], f["level"], f["peak_stitches"]) for f in case["crochetability"]] == [
        ("头部", "block", 12)]
    assert report["summary"]["crochetable_rate"] == 0.0
    assert report["summary"]["passed"] is False


def test_default_runner_scores_crochetability_instead_of_raising(tmp_path, monkeypatch):
    seen = {}
    real = PipelineOrchestrator.run_full_pipeline

    def spy(self, image, **kwargs):
        seen.update(kwargs)
        return real(self, image, **kwargs)

    monkeypatch.setattr(PipelineOrchestrator, "run_full_pipeline", spy)
    _single_case(tmp_path, ["头部", "身体", "手臂", "腿部"])
    case = evaluate_dataset(tmp_path)["cases"][0]
    assert seen["enforce_crochetability"] is False
    assert case["error"] is None and case["crochetable"] is True
    assert all(value is None or type(value) is bool for value in case["review_hints"].values())


def test_declared_ring_start_does_not_excuse_other_parade_failures(tmp_path):
    _single_case(tmp_path, ["头部", "裙子"], flare=True)
    result = _valid_result(["头部"], ["蓝色"], flare=True)
    result["params"]["parts"][0]["rounds"].append(
        {"row": 5, "stitches": 25, "increase": 2, "decrease": 1})
    case = evaluate_dataset(tmp_path, runner=lambda _image: result)["cases"][0]
    assert case["parade_export"]["unsupported_constructions"] == [
        {"part": "裙子", "construction": "ring_start"}]
    assert case["parade_export"]["failures"]
    assert case["parade_export_ok"] is False and case["parade_complete"] is False
    assert not case["passed"]


def _preview_manifest(cases, development=("dev-1",)):
    payload = _manifest(cases)
    payload["schema_version"] = 3
    payload["development_work_ids"] = list(development)
    return payload


def test_v4_preview_labels_quantity_and_all_dominant_colors(tmp_path):
    digest = _write_image(tmp_path / "sample.png", (10, 30, 200))
    case = _case("sample", "sample.png", digest, ["头部"], flare=False, colors=["蓝色", "红色"])
    case["work_id"] = "work-1"
    case["expected"]["part_quantities"] = {"头部": 2}
    payload = _preview_manifest([case])
    (tmp_path / "eval_manifest.json").write_text(json.dumps(payload), encoding="utf-8")
    report = evaluate_dataset(tmp_path, release=True,
                              runner=lambda _: _valid_result(["头部"], ["蓝色"], flare=False))
    scored = report["cases"][0]
    assert scored["color_top3_match"] is True  # historical any-hit metric retained
    assert scored["color_set_recall"] == 0.5
    assert scored["actual_part_quantities"] == {"头部": 1}
    assert scored["part_quantities_exact"] is False
    readiness = report["release_readiness"]
    assert report["report_schema_version"] == 7
    assert readiness["policy_version"] == 4
    assert readiness["policy_status"] == "candidate_preview_not_adopted"
    assert not readiness["automated_passed"] and not readiness["release_approved"]
    assert not readiness["preview_automated_passed"]
    assert readiness["quality_metrics"]["required_part_positive_works"]["帽子"] == 0
    assert any("custom runners" in reason for reason in readiness["blocking_reasons"])


def test_v4_preview_blocks_shared_work_identity_across_and_within_holdout(tmp_path):
    cases = []
    for i in range(2):
        name = f"{i}.png"
        digest = _write_image(tmp_path / name, (i, 30, 200))
        case = _case(str(i), name, digest, ["头部"], flare=False, colors=["蓝色"])
        case["work_id"] = "dev-1"
        case["expected"]["part_quantities"] = {"头部": 1}
        cases.append(case)
    (tmp_path / "eval_manifest.json").write_text(json.dumps(_preview_manifest(cases)), encoding="utf-8")
    report = evaluate_dataset(tmp_path, release=True,
                              runner=lambda _: _valid_result(["头部"], ["蓝色"], flare=False))
    readiness = report["release_readiness"]
    metrics = readiness["quality_metrics"]
    assert metrics["unique_holdout_works"] == 1
    assert metrics["required_part_positive_works"]["头部"] == 1
    assert metrics["declared_work_overlap_count"] == 1
    assert any("inventories overlap" in reason for reason in readiness["blocking_reasons"])
    assert any("one scored holdout photo" in reason for reason in readiness["blocking_reasons"])


@pytest.mark.parametrize("mutation", [
    lambda payload: payload.pop("development_work_ids"),
    lambda payload: payload["cases"][0].pop("work_id"),
    lambda payload: payload["cases"][0]["expected"].pop("part_quantities"),
    lambda payload: payload["cases"][0]["expected"].update(part_quantities={"头部": True}),
    lambda payload: payload["cases"][0]["expected"].update(part_quantities={"帽子": 1}),
])
def test_v4_preview_requires_explicit_work_identity_and_quantity_truth(mutation):
    case = _case("case", "sample.png", "a" * 64, ["头部"], flare=False, colors=["蓝色"])
    case["work_id"] = "work-1"
    case["expected"]["part_quantities"] = {"头部": 1}
    payload = _preview_manifest([case])
    mutation(payload)
    with pytest.raises(ValueError):
        EvaluationManifest.model_validate(payload)


def test_v4_preview_gate_has_a_satisfiable_independent_coverage_contract():
    # Pure gate fixture, not a real-photo or production-runner claim.
    import app.evaluation as evaluation

    cases = []
    scored = []
    tags = ["full-body", "half-body", "occluded", "plain-background", "complex-background", "low-contrast"]
    for i in range(30):
        parts = ["头部", "身体", "手臂", "腿部"]
        if i < 20:
            parts.append(("尾巴", "耳朵", "帽子", "裙子")[i // 5])
        case = _case(str(i), f"{i}.png", f"{i:064x}", parts,
                     flare="裙子" in parts, colors=["蓝色", "红色"], tags=[tags[i % 6]])
        case["work_id"] = f"holdout-{i}"
        case["expected"]["part_quantities"] = dict.fromkeys(parts, 1)
        cases.append(case)
        scored.append({"part_quantities_exact": True, "color_set_recall": 1.0,
                       "color_set_precision": 1.0, "expected_parts": parts, "actual_parts": parts,
                       "parts_exact": True, "part_recall": 1.0, "delivery_consistent": True,
                       "expected_flare": "裙子" in parts, "flare_match": True, "color_top3_match": True,
                       "pattern_valid": True, "crochetable": True, "parade_export_ok": True,
                       "review_hints": dict.fromkeys(("耳朵", "裙子", "尾巴"))})
    manifest = EvaluationManifest.model_validate(_preview_manifest(cases))
    metrics, blockers = evaluation._policy_v4_preview(manifest, scored, None)
    assert not blockers
    assert metrics["unique_holdout_works"] == 30
    assert metrics["required_part_positive_works"]["帽子"] == 5
    assert metrics["optional_part_negative_works"]["帽子"] == 25
    totals = evaluation._EvaluationTotals(case_reports=scored, part_f1_values=[1.0] * 30,
                                          flare_matches=[1.0] * 30, color_matches=[1.0] * 30,
                                          pattern_valid_values=[1.0] * 30, crochetable_values=[1.0] * 30,
                                          parade_export_values=[1.0] * 30, case_pass_values=[1.0] * 30,
                                          tag_counts=dict.fromkeys(tags, 5))
    report = evaluation._evaluation_report(
        manifest, evaluation.EvaluationThresholds(min_cases=30), totals, None, True)
    readiness = report["release_readiness"]
    assert readiness["v3_criteria_met"] and readiness["preview_automated_passed"]
    assert readiness["preview_blocking_reasons"] == []
    assert not readiness["automated_passed"] and not readiness["release_approved"]
    assert readiness["blocking_reasons"] == ["policy v4 preview has not been adopted for release evidence"]
    non_strict = evaluation._evaluation_report(manifest, manifest.thresholds, totals, None, False)
    assert not non_strict["release_readiness"]["preview_automated_passed"]


@pytest.mark.parametrize("preview_passed", [True, False])
def test_v4_preview_cli_cannot_signal_a_formal_release_pass(monkeypatch, preview_passed):
    def evaluate(_path, *, release=False):
        assert release
        return {"summary": {"cases": 30, "macro_part_f1": 1.0, "case_pass_rate": 1.0, "passed": True},
                "release_readiness": {"policy_status": "candidate_preview_not_adopted",
                                      "automated_passed": False, "release_approved": False,
                                      "preview_automated_passed": preview_passed,
                                      "preview_blocking_reasons": [] if preview_passed else ["quantity"],
                                      "blocking_reasons": ["preview not adopted"]}}

    monkeypatch.setattr("app.evaluation.evaluate_dataset", evaluate)
    assert main(["--dataset", "unused", "--release", "--allow-fail"]) == 2
    assert main(["--dataset", "unused", "--preview-v4", "--allow-fail"]) == (0 if preview_passed else 2)


def test_preview_mode_rejects_schema_two_report(monkeypatch):
    monkeypatch.setattr("app.evaluation.evaluate_dataset", lambda *_args, **_kwargs: {
        "release_readiness": {"policy_version": 3, "automated_passed": True},
    })
    assert main(["--dataset", "unused", "--preview-v4"]) == 1
