"""Auditable local evaluation for authorized real-photo datasets.

The evaluator is deliberately local-only: it never sends dataset images to an
LLM provider.  A versioned manifest freezes labels, usage approval and file
hashes; the JSON report records both per-case evidence and aggregate gates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Annotated, Any, Literal

from PIL import Image
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.colors import YARN_COLORS
from app.models.sizing import DEFAULT_PROPORTION_STYLE
from app.schemas import PART_NAMES, ResultData
from app.utils.images import MAX_UPLOAD_MB, load_image_bytes, load_image_file

MANIFEST_NAME = "eval_manifest.json"
MANIFEST_SCHEMA_VERSION = Literal[2, 3]
PREVIEW_REPORT_SCHEMA_VERSION = 7
# Frozen candidate scope; adding a PartKind does not silently alter this policy.
V4_REQUIRED_PARTS = ("头部", "身体", "手臂", "腿部", "尾巴", "耳朵", "帽子", "裙子")
V4_OPTIONAL_PARTS = ("尾巴", "耳朵", "帽子", "裙子")
REPORT_SCHEMA_VERSION = 6
MAX_MANIFEST_BYTES = 1_000_000
MAX_CASES = 500
ALLOWED_IMAGE_SUFFIXES = frozenset({".jpg", ".jpeg", ".png"})
REVIEW_HINT_FLAGS = {"耳朵": "possible_ears", "裙子": "possible_skirt", "尾巴": "possible_tail"}

EvaluationRunner = Callable[[Image.Image], Mapping[str, Any]]
WorkId = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")]


class EvaluationDatasetError(ValueError):
    """The dataset contract is invalid before evaluation can safely start."""


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class DatasetMetadata(_StrictModel):
    name: str = Field(min_length=1, max_length=100)
    version: str = Field(min_length=1, max_length=40)
    rights_basis: Literal[
        "self_owned", "consented", "licensed", "public_domain", "mixed"
    ]
    evaluation_use_approved: Literal[True]
    contains_personal_data: bool
    retention_policy: str = Field(min_length=1, max_length=500)
    notes: str | None = Field(default=None, max_length=1000)


class ExpectedLabels(_StrictModel):
    parts: list[str] = Field(min_length=1, max_length=len(PART_NAMES))
    flare: bool | None = None
    dominant_colors: list[str] = Field(default_factory=list, max_length=3)
    # Schema 3 preview only: independent human-labelled physical quantities.
    part_quantities: dict[str, Annotated[int, Field(strict=True, ge=1, le=20)]] | None = None

    @model_validator(mode="after")
    def _quantity_labels(self) -> ExpectedLabels:
        if self.part_quantities is not None and set(self.part_quantities) != set(self.parts):
            raise ValueError("part_quantities must label exactly the expected parts")
        return self

    @field_validator("parts")
    @classmethod
    def _canonical_parts(cls, value: list[str]) -> list[str]:
        if len(set(value)) != len(value):
            raise ValueError("parts must not contain duplicates")
        unknown = sorted(set(value) - set(PART_NAMES))
        if unknown:
            raise ValueError(f"unknown canonical parts: {unknown}")
        return value

    @field_validator("dominant_colors")
    @classmethod
    def _canonical_colors(cls, value: list[str]) -> list[str]:
        if len(set(value)) != len(value):
            raise ValueError("dominant_colors must not contain duplicates")
        known = {name for _rgb, name in YARN_COLORS}
        unknown = sorted(set(value) - known)
        if unknown:
            raise ValueError(f"unknown yarn colors: {unknown}")
        return value


class CaseRightsEvidence(_StrictModel):
    """Per-image evidence; attribution or takedown promises are not authorization."""

    copyright_basis: Literal[
        "self_owned", "written_permission", "open_license", "public_domain"
    ]
    author_or_rightsholder: str = Field(min_length=1, max_length=200)
    source_url: str | None = Field(default=None, max_length=1000)
    license_identifier: str | None = Field(default=None, max_length=100)
    license_url: str | None = Field(default=None, max_length=1000)
    permission_reference: str | None = Field(
        default=None,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$",
    )
    verified_on: date
    depicts_identifiable_person: bool
    subject_authorization: Literal["not_applicable", "self", "documented_consent"]
    evaluation_use_approved: Literal[True]
    redistribution_allowed: bool

    @field_validator("source_url", "license_url")
    @classmethod
    def _https_url(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"https://[^\s]+", value):
            raise ValueError("rights evidence URLs must use https")
        return value

    @field_validator("verified_on")
    @classmethod
    def _not_in_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("verified_on cannot be in the future")
        return value

    @model_validator(mode="after")
    def _evidence_contract(self) -> CaseRightsEvidence:
        if self.copyright_basis in {"self_owned", "written_permission"}:
            if self.permission_reference is None:
                raise ValueError(
                    "self-owned and permission-based images require a permission_reference"
                )
        else:
            missing = [
                field
                for field in ("source_url", "license_identifier", "license_url")
                if getattr(self, field) is None
            ]
            if missing:
                raise ValueError(
                    "open-license and public-domain images require source_url, "
                    "license_identifier, and license_url"
                )

        if self.depicts_identifiable_person:
            if self.subject_authorization == "not_applicable":
                raise ValueError(
                    "identifiable people require self or documented subject authorization"
                )
        elif self.subject_authorization != "not_applicable":
            raise ValueError(
                "subject_authorization must be not_applicable when no person is identifiable"
            )
        return self


class EvaluationCase(_StrictModel):
    id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
    file: str = Field(min_length=1, max_length=255)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    rights: CaseRightsEvidence
    expected: ExpectedLabels
    work_id: WorkId | None = None
    tags: list[str] = Field(min_length=1, max_length=12)
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("file")
    @classmethod
    def _relative_file(cls, value: str) -> str:
        path = Path(value)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("file must be a relative path inside the dataset")
        if path.suffix.lower() not in ALLOWED_IMAGE_SUFFIXES:
            raise ValueError(f"unsupported image suffix: {path.suffix}")
        return value

    @field_validator("tags")
    @classmethod
    def _searchable_tags(cls, value: list[str]) -> list[str]:
        if len(set(value)) != len(value):
            raise ValueError("tags must not contain duplicates")
        invalid = [tag for tag in value if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,39}", tag)]
        if invalid:
            raise ValueError(f"invalid tags: {invalid}")
        return value


class EvaluationThresholds(_StrictModel):
    min_cases: int = Field(default=20, ge=1, le=MAX_CASES)
    min_case_part_recall: float = Field(default=0.50, ge=0.0, le=1.0)
    min_macro_part_f1: float = Field(default=0.60, ge=0.0, le=1.0)
    min_case_pass_rate: float = Field(default=0.80, ge=0.0, le=1.0)
    min_flare_accuracy: float = Field(default=0.80, ge=0.0, le=1.0)
    min_color_top3_accuracy: float = Field(default=0.80, ge=0.0, le=1.0)
    min_pattern_valid_rate: float = Field(default=1.0, ge=0.0, le=1.0)
    min_parade_export_rate: float = Field(default=1.0, ge=0.0, le=1.0)
    min_crochetable_rate: float = Field(default=1.0, ge=0.0, le=1.0)


class EvaluationManifest(_StrictModel):
    schema_version: Literal[MANIFEST_SCHEMA_VERSION]
    dataset: DatasetMetadata
    development_work_ids: list[WorkId] | None = Field(default=None, min_length=1, max_length=5000)
    thresholds: EvaluationThresholds = Field(default_factory=EvaluationThresholds)
    cases: list[EvaluationCase] = Field(min_length=1, max_length=MAX_CASES)

    @model_validator(mode="after")
    def _unique_case_identity(self) -> EvaluationManifest:
        ids = [case.id for case in self.cases]
        files = [case.file for case in self.cases]
        if len(set(ids)) != len(ids):
            raise ValueError("case ids must be unique")
        if len(set(files)) != len(files):
            raise ValueError("case files must be unique")

        if self.schema_version == 2:
            if self.development_work_ids is not None or any(
                case.work_id is not None or case.expected.part_quantities is not None for case in self.cases
            ):
                raise ValueError("work identity and quantity truth require schema_version 3")
        else:
            if self.development_work_ids is None:
                raise ValueError("schema_version 3 requires a declared development_work_ids inventory")
            if len(set(self.development_work_ids)) != len(self.development_work_ids):
                raise ValueError("development_work_ids must be unique")
            for case in self.cases:
                if (case.work_id is None or case.expected.part_quantities is None
                        or not case.expected.dominant_colors):
                    raise ValueError("schema_version 3 requires work_id, part_quantities and dominant_colors")

        dataset_bases = {
            {
                "self_owned": "self_owned",
                "written_permission": "consented",
                "open_license": "licensed",
                "public_domain": "public_domain",
            }[case.rights.copyright_basis]
            for case in self.cases
        }
        expected_basis = next(iter(dataset_bases)) if len(dataset_bases) == 1 else "mixed"
        if self.dataset.rights_basis != expected_basis:
            raise ValueError(
                "dataset rights_basis does not match per-case evidence: "
                f"expected {expected_basis!r}"
            )
        if (
            any(case.rights.depicts_identifiable_person for case in self.cases)
            and not self.dataset.contains_personal_data
        ):
            raise ValueError(
                "dataset containing an identifiable person must declare personal data"
            )
        return self


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise EvaluationDatasetError(f"manifest contains duplicate key: {key}")
        result[key] = value
    return result


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _case_path(root: Path, case: EvaluationCase) -> Path:
    candidate = (root / case.file).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise EvaluationDatasetError(f"{case.id}: file escapes dataset root") from exc
    if not candidate.is_file():
        raise EvaluationDatasetError(f"{case.id}: image does not exist: {case.file}")
    size = candidate.stat().st_size
    if size > MAX_UPLOAD_MB * 1024 * 1024:
        raise EvaluationDatasetError(
            f"{case.id}: image exceeds {MAX_UPLOAD_MB}MB limit: {case.file}"
        )
    actual = _sha256(candidate)
    if actual != case.sha256:
        raise EvaluationDatasetError(
            f"{case.id}: sha256 mismatch for {case.file}; expected {case.sha256}, got {actual}"
        )
    image = load_image_file(candidate)
    if image is None:
        raise EvaluationDatasetError(f"{case.id}: unable to decode image: {case.file}")
    image.close()
    return candidate


def load_evaluation_dataset(
    dataset_dir: str | Path,
) -> tuple[Path, EvaluationManifest, list[tuple[EvaluationCase, Path]]]:
    """Validate a manifest and freeze every case to its approved file hash."""
    root = Path(dataset_dir).expanduser().resolve()
    if not root.is_dir():
        raise EvaluationDatasetError(f"dataset directory does not exist: {root}")
    manifest_path = root / MANIFEST_NAME
    if not manifest_path.is_file():
        raise EvaluationDatasetError(f"missing {MANIFEST_NAME}: {root}")
    if manifest_path.stat().st_size > MAX_MANIFEST_BYTES:
        raise EvaluationDatasetError("evaluation manifest exceeds 1MB limit")
    try:
        payload = json.loads(
            manifest_path.read_text(encoding="utf-8"),
            object_pairs_hook=_reject_duplicate_keys,
        )
        manifest = EvaluationManifest.model_validate(payload)
    except EvaluationDatasetError:
        raise
    except Exception as exc:
        raise EvaluationDatasetError(f"invalid evaluation manifest: {exc}") from exc
    prepared = [(case, _case_path(root, case)) for case in manifest.cases]
    return root, manifest, prepared


def _default_local_runner() -> EvaluationRunner:
    from app.models.orchestrator import PipelineOrchestrator

    orchestrator = PipelineOrchestrator()

    def _run(image: Image.Image) -> ResultData:
        # 可钩性在报告里逐例统计；门禁抛错会把整例记为管线错误，丢掉其他指标。
        # 与无交互 CLI 共用自动候选交付；评测只计实际生成的部件。
        return orchestrator.run_full_pipeline(
            image,
            vision_mode="local",
            target_height_cm=18.0,
            target_height_source="evaluation_reference",
            enforce_crochetability=False,
        )

    return _run


def _part_quantities(parts: list, quantity_key: str) -> dict[str, int]:
    """Compare physical copies, expanding only genuine generated one-piece parts."""
    from app.models.parts import _ONE_PIECE_NAME
    from app.utils.counts import integer_count

    counts: dict[str, int] = {}
    for raw in parts:
        part = raw if isinstance(raw, dict) else raw.model_dump()
        name = part.get("name")
        names: tuple[Any, ...]
        if name == _ONE_PIECE_NAME:
            if quantity_key != "quantity" or part.get("type") != "onepiece":
                raise ValueError("combined head/body requires a onepiece pattern")
            names = ("头部", "身体")
        else:
            names = (name,)
        quantity = integer_count(part.get(quantity_key, 1))
        if not 1 <= quantity <= 20:
            raise ValueError("part quantity must be between 1 and 20")
        for expanded in names:
            if not isinstance(expanded, str) or not expanded.strip() or expanded in counts:
                raise ValueError("invalid or duplicate delivered part")
            counts[expanded] = quantity
    return counts


def _part_metrics(expected: set[str], actual: set[str]) -> tuple[float, float, float]:
    true_positive = len(expected & actual)
    precision = true_positive / len(actual) if actual else 0.0
    recall = true_positive / len(expected)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def _mean(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 4) if values else None


def _review_hints(result: Mapping[str, Any] | None) -> dict[str, bool | None]:
    """Read only explicit hint flags; missing evidence is not a negative hint."""
    meta = result.get("vision_meta") if result is not None else None
    if not isinstance(meta, Mapping):
        meta = {}
    values = {name: meta.get(flag) for name, flag in REVIEW_HINT_FLAGS.items()}
    return {name: value if type(value) is bool else None for name, value in values.items()}


def _review_hint_metrics(cases: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Score optional review prompts against labeled parts, outside release gates."""
    metrics: dict[str, dict[str, Any]] = {}
    for name in REVIEW_HINT_FLAGS:
        observed = [case for case in cases if case["review_hints"][name] is not None]
        tp = sum(case["review_hints"][name] and name in case["expected_parts"] for case in observed)
        fp = sum(case["review_hints"][name] and name not in case["expected_parts"] for case in observed)
        fn = sum(not case["review_hints"][name] and name in case["expected_parts"] for case in observed)
        metrics[name] = {
            "observed_cases": len(observed), "unavailable_cases": len(cases) - len(observed),
            "true_positives": tp, "false_positives": fp, "false_negatives": fn,
            "precision": round(tp / (tp + fp), 4) if tp + fp else None,
            "recall": round(tp / (tp + fn), 4) if tp + fn else None,
        }
    return metrics


def _application_version() -> str:
    try:
        return version("crochet-photo2pattern")
    except PackageNotFoundError:
        return "source-tree"


@dataclass
class _EvaluationTotals:
    """Mutable accumulators scoped to one dataset evaluation."""
    case_reports: list[dict[str, Any]] = field(default_factory=list)
    part_f1_values: list[float] = field(default_factory=list)
    flare_matches: list[float] = field(default_factory=list)
    color_matches: list[float] = field(default_factory=list)
    pattern_valid_values: list[float] = field(default_factory=list)
    crochetable_values: list[float] = field(default_factory=list)
    parade_export_values: list[float] = field(default_factory=list)
    parade_complete_values: list[float] = field(default_factory=list)
    parade_syntax_values: list[float] = field(default_factory=list)
    case_pass_values: list[float] = field(default_factory=list)
    pipeline_errors: int = 0
    tag_counts: dict[str, int] = field(default_factory=dict)


def _evaluate_case(
    case: EvaluationCase, image_path: Path, run_case: EvaluationRunner,
    thresholds: EvaluationThresholds, totals: _EvaluationTotals,
) -> None:
    """Score one frozen image, recording failures and evidence."""
    for tag in case.tags:
        totals.tag_counts[tag] = totals.tag_counts.get(tag, 0) + 1
    expected_parts = set(case.expected.parts)
    delivered: dict[str, int] = {}
    try:
        # Hash and decode the same bounded, immutable read. Reopening the
        # path for either operation can attribute different pixels to this hash.
        limit = MAX_UPLOAD_MB * 1024 * 1024
        with image_path.open("rb") as handle:
            image_bytes = handle.read(limit + 1)
        if len(image_bytes) > limit:
            raise EvaluationDatasetError(f"{case.id}: image exceeds {MAX_UPLOAD_MB}MB limit")
        actual_sha = hashlib.sha256(image_bytes).hexdigest()
        if actual_sha != case.sha256:
            raise EvaluationDatasetError(
                f"{case.id}: dataset file changed during evaluation: {case.file}; "
                f"expected {case.sha256}, got {actual_sha}"
            )
        image = load_image_bytes(image_bytes)
        del image_bytes
        if image is None:
            raise EvaluationDatasetError(f"unable to decode image: {case.file}")
        try:
            result = run_case(image)
        finally:
            image.close()

        analysis = result.get("analysis") or {}
        analysis_parts = set(analysis.get("parts") or [])
        delivered = _part_quantities((result.get("params") or {}).get("parts") or [], "quantity")
        designed = _part_quantities((result.get("structure") or {}).get("parts") or [], "count")
        actual_parts = set(delivered)
        delivery_consistent = bool(delivered and delivered == designed and actual_parts == analysis_parts)
        precision, recall, part_f1 = _part_metrics(expected_parts, actual_parts)
        structure_parts = (result.get("structure") or {}).get("parts") or []
        got_flare = any(
            (part.get("name") if isinstance(part, dict) else getattr(part, "name", None))
            == "裙子"
            for part in structure_parts
        )
        colors = list(analysis.get("recommended_colors") or [])[:3]
        flare_match = (
            got_flare == case.expected.flare if case.expected.flare is not None else None
        )
        color_match = (
            bool(set(case.expected.dominant_colors) & set(colors))
            if case.expected.dominant_colors
            else None
        )

        from app.models.validator import validate_pattern

        validation = validate_pattern(result.get("params") or {})
        pattern_valid = bool(validation["ok"] and validation["checked"] > 0)
        from dataclasses import asdict

        from app.models.crochetability import at_or_above, crochetability_findings

        findings = crochetability_findings(result.get("params") or {})
        crochetable = not at_or_above(findings, "block")
        # tier-2（CrochetBench 口径）：结果能否翻译为 CrochetPARADE DSL——
        # 代数自检之外的"可执行正确性"最近似代理（其官方 translator 为
        # GPL，不作依赖；这里校验导出 + emitter-level 语法自检）
        from app.utils.parade_export import export_parade_report, lint_parade_dsl

        parade_detail = None
        try:
            parade = export_parade_report(result)
            parade_syntax_ok = not lint_parade_dsl(parade.text)
            # 策略 v3：导出器已声明不支持的构造（环形起针、跨部件预留半针
            # 接合）单列；其余内容必须完整翻译。严格完整率另行报告。
            parade_export_ok = bool(parade_syntax_ok and not parade.failures)
            parade_complete = bool(parade_syntax_ok and parade.complete)
            parade_detail = {k: v for k, v in asdict(parade).items() if k != "text"}
        except Exception:
            parade_syntax_ok = False
            parade_export_ok = False
            parade_complete = False
        case_passed = bool(
            delivery_consistent
            and recall >= thresholds.min_case_part_recall
            and (flare_match is not False)
            and (color_match is not False)
            and pattern_valid
            and crochetable
            and parade_export_ok
        )
        case_report = {
            "id": case.id,
            "file": case.file,
            "sha256": case.sha256,
            "rights": case.rights.model_dump(mode="json"),
            "tags": case.tags,
            "expected_parts": sorted(expected_parts),
            "actual_parts": sorted(actual_parts),
            "review_hints": _review_hints(result),
            "part_precision": round(precision, 4),
            "part_recall": round(recall, 4),
            "part_f1": round(part_f1, 4),
            "parts_exact": actual_parts == expected_parts,
            "delivery_consistent": delivery_consistent,
            "expected_flare": case.expected.flare,
            "actual_flare": got_flare,
            "flare_match": flare_match,
            "expected_dominant_colors": case.expected.dominant_colors,
            "actual_colors_top3": colors,
            "color_top3_match": color_match,
            "pattern_valid": pattern_valid,
            "crochetable": crochetable,
            "crochetability": [asdict(f) for f in findings],
            "parade_export_ok": parade_export_ok,
            "parade_complete": parade_complete,
            "parade_syntax_ok": parade_syntax_ok,
            "parade_export": parade_detail,
            "pattern_issues": validation["issues"],
            "passed": case_passed,
            "error": None,
        }
    except Exception as exc:
        totals.pipeline_errors += 1
        part_f1 = 0.0
        flare_match = False if case.expected.flare is not None else None
        color_match = False if case.expected.dominant_colors else None
        pattern_valid = False
        crochetable = False
        parade_export_ok = False
        parade_complete = False
        parade_syntax_ok = False
        case_passed = False
        case_report = {
            "id": case.id,
            "file": case.file,
            "sha256": case.sha256,
            "rights": case.rights.model_dump(mode="json"),
            "tags": case.tags,
            "expected_parts": sorted(expected_parts),
            "actual_parts": [],
            "review_hints": _review_hints(None),
            "part_precision": 0.0,
            "part_recall": 0.0,
            "part_f1": 0.0,
            "parts_exact": False,
            "delivery_consistent": False,
            "expected_flare": case.expected.flare,
            "actual_flare": None,
            "flare_match": flare_match,
            "expected_dominant_colors": case.expected.dominant_colors,
            "actual_colors_top3": [],
            "color_top3_match": color_match,
            "pattern_valid": False,
            "crochetable": False,
            "crochetability": [],
            "parade_export_ok": False,
            "parade_complete": False,
            "parade_syntax_ok": False,
            "parade_export": None,
            "pattern_issues": [],
            "passed": False,
            "error": {"type": type(exc).__name__, "message": str(exc)[:500]},
        }

    # Retain the exact schema-2 report contract. Schema 3 has independently
    # labelled counts and a simultaneous dominant palette, not alternatives.
    if case.work_id is not None and case.expected.part_quantities is not None:
        actual_quantities = delivered if case_report["error"] is None else {}
        expected_colors = set(case.expected.dominant_colors)
        actual_colors = set(case_report["actual_colors_top3"])
        shared_colors = len(expected_colors & actual_colors)
        case_report.update({
            "work_id": case.work_id,
            "expected_part_quantities": case.expected.part_quantities,
            "actual_part_quantities": actual_quantities,
            "part_quantities_exact": actual_quantities == case.expected.part_quantities,
            "color_set_recall": shared_colors / len(expected_colors) if expected_colors else 0.0,
            "color_set_precision": shared_colors / len(actual_colors) if actual_colors else 0.0,
        })

    totals.part_f1_values.append(part_f1)
    if flare_match is not None:
        totals.flare_matches.append(float(flare_match))
    if color_match is not None:
        totals.color_matches.append(float(color_match))
    totals.pattern_valid_values.append(float(pattern_valid))
    totals.crochetable_values.append(float(crochetable))
    totals.parade_export_values.append(float(parade_export_ok))
    totals.parade_complete_values.append(float(parade_complete))
    totals.parade_syntax_values.append(float(parade_syntax_ok))
    totals.case_pass_values.append(float(case_passed))
    totals.case_reports.append(case_report)


def _policy_v4_preview(
    manifest: EvaluationManifest, cases: list[dict[str, Any]], runner: EvaluationRunner | None,
) -> tuple[dict[str, Any], list[str]]:
    """Candidate-only coverage and truth gates, in addition to the policy-3 floors."""
    work_ids = {case.work_id for case in manifest.cases if case.work_id is not None}
    overlap = work_ids.intersection(manifest.development_work_ids or ())
    positive = {
        name: len({case.work_id for case in manifest.cases if name in case.expected.parts})
        for name in V4_REQUIRED_PARTS
    }
    negative = {
        name: len({case.work_id for case in manifest.cases if name not in case.expected.parts})
        for name in V4_OPTIONAL_PARTS
    }
    quantity_rate = _mean([float(case["part_quantities_exact"]) for case in cases])
    palette_recall = _mean([case["color_set_recall"] for case in cases])
    palette_precision = _mean([case["color_set_precision"] for case in cases])
    reasons = []
    if len(work_ids) < 30:
        reasons.append("v4 preview requires at least 30 independent holdout works")
    if len(work_ids) != len(manifest.cases):
        reasons.append("v4 preview allows only one scored holdout photo per work_id")
    if overlap:
        reasons.append("v4 preview: development and holdout work_id inventories overlap")
    sparse_positive = [name for name, count in positive.items() if count < 5]
    sparse_negative = [name for name, count in negative.items() if count < 5]
    if sparse_positive:
        reasons.append("v4 preview requires 5 positive works per required part: "
                       + ", ".join(sparse_positive))
    if sparse_negative:
        reasons.append("v4 preview requires 5 negative works per optional part: "
                       + ", ".join(sparse_negative))
    if quantity_rate is None or quantity_rate < 0.8:
        reasons.append("v4 preview requires exact delivered part quantities in at least 80% of cases")
    if palette_recall is None or palette_recall < 0.8:
        reasons.append("v4 preview requires mean dominant-color set recall of at least 0.8")
    if runner is not None:
        reasons.append("v4 preview: custom runners are diagnostic only, not default-pipeline evidence")
    return {
        "unique_holdout_works": len(work_ids),
        "declared_development_works": len(manifest.development_work_ids or ()),
        "declared_work_overlap_count": len(overlap),
        "required_part_positive_works": positive,
        "optional_part_negative_works": negative,
        "part_quantities_exact_rate": quantity_rate,
        "dominant_color_set_recall": palette_recall,
        "dominant_color_set_precision": palette_precision,
    }, reasons


def _evaluation_report(
    manifest: EvaluationManifest, thresholds: EvaluationThresholds, totals: _EvaluationTotals,
    runner: EvaluationRunner | None, release: bool,
) -> dict[str, Any]:
    """Aggregate scored cases and evaluate release policy."""
    macro_part_f1 = _mean(totals.part_f1_values)
    flare_accuracy = _mean(totals.flare_matches)
    color_top3_accuracy = _mean(totals.color_matches)
    pattern_valid_rate = _mean(totals.pattern_valid_values)
    crochetable_rate = _mean(totals.crochetable_values)
    parade_export_rate = _mean(totals.parade_export_values)
    case_pass_rate = _mean(totals.case_pass_values)
    passed = bool(
        len(totals.case_reports) >= thresholds.min_cases
        and macro_part_f1 is not None
        and macro_part_f1 >= thresholds.min_macro_part_f1
        and case_pass_rate is not None
        and case_pass_rate >= thresholds.min_case_pass_rate
        and pattern_valid_rate is not None
        and pattern_valid_rate >= thresholds.min_pattern_valid_rate
        and crochetable_rate is not None
        and crochetable_rate >= thresholds.min_crochetable_rate
        and parade_export_rate is not None
        and parade_export_rate >= thresholds.min_parade_export_rate
        and (flare_accuracy is None or flare_accuracy >= thresholds.min_flare_accuracy)
        and (
            color_top3_accuracy is None
            or color_top3_accuracy >= thresholds.min_color_top3_accuracy
        )
    )
    unique_images = len({case.sha256 for case in manifest.cases})
    required_groups = {
        "full_body": {"full-body"},
        "close_framing": {"half-body", "close-up"},
        "pose_or_occlusion": {"seated", "occluded"},
        "plain_background": {"plain-background"},
        "complex_background": {"complex-background"},
        "low_contrast": {"low-contrast"},
    }
    missing_groups = [name for name, tags in required_groups.items()
                      if not tags.intersection(totals.tag_counts)]
    reasons = []
    if unique_images < 30:
        reasons.append("requires at least 30 distinct image SHA-256 hashes")
    if unique_images != len(manifest.cases):
        reasons.append("duplicate image content must be removed")
    if missing_groups:
        reasons.append("missing scene groups: " + ", ".join(missing_groups))
    if (len(totals.flare_matches) != len(totals.case_reports)
            or len(totals.color_matches) != len(totals.case_reports)):
        reasons.append("every case requires flare and dominant-color labels")
    if {case.expected.flare for case in manifest.cases} != {True, False}:
        reasons.append("requires both flare-positive and flare-negative labels")
    fixed_case_pass_rate = _mean([
        float(c.get("part_recall", 0) >= 0.5
              and c["flare_match"] is True and c["color_top3_match"] is True
              and c["pattern_valid"] and c["crochetable"] and c["parade_export_ok"])
        for c in totals.case_reports
    ])
    fixed_quality = bool(
        macro_part_f1 is not None and macro_part_f1 >= 0.6
        and fixed_case_pass_rate is not None and fixed_case_pass_rate >= 0.8
        and flare_accuracy is not None and flare_accuracy >= 0.8
        and color_top3_accuracy is not None and color_top3_accuracy >= 0.8
        and pattern_valid_rate == 1 and crochetable_rate == 1 and parade_export_rate == 1
    )
    if not fixed_quality or not passed:
        reasons.append("quality metrics do not meet release floors and configured thresholds")
    # Policy v2: evaluate minority classes and the artifact, not just the
    # average recognition score. These are engineering acceptance floors.
    exact_rate = _mean([float(c["parts_exact"]) for c in totals.case_reports])
    labels = sorted({name for c in totals.case_reports for name in c["expected_parts"]})
    part_recall = {
        name: _mean([float(name in c["actual_parts"]) for c in totals.case_reports
                     if name in c["expected_parts"]]) for name in labels
    }
    flare_recall = {
        str(label).lower(): _mean([float(c["flare_match"] is True) for c in totals.case_reports
                                  if c["expected_flare"] is label]) for label in (True, False)
    }
    baseline = {"头部", "身体", "手臂", "腿部"}
    baseline_f1 = _mean([_part_metrics(set(c["expected_parts"]), baseline)[2] for c in totals.case_reports])
    sparse_groups = [name for name, tags in required_groups.items()
                     if sum(bool(tags.intersection(c.tags)) for c in manifest.cases) < 5]
    if sparse_groups:
        reasons.append("requires at least 5 cases per scene group: " + ", ".join(sparse_groups))
    if any(sum(c.expected.flare is label for c in manifest.cases) < 5 for label in (True, False)):
        reasons.append("requires at least 5 flare-positive and 5 flare-negative cases")
    if exact_rate is None or exact_rate < 0.8:
        reasons.append("delivered part exact-match rate must be at least 0.8")
    if any(value is None or value < 0.8 for value in [*part_recall.values(), *flare_recall.values()]):
        reasons.append("each part and each flare class requires recall of at least 0.8")
    if any(not c["delivery_consistent"] for c in totals.case_reports):
        reasons.append("analysis, structure and delivered parts/counts must agree in every case")
    if macro_part_f1 is None or baseline_f1 is None or macro_part_f1 <= baseline_f1:
        reasons.append("delivered part macro F1 must exceed the fixed humanoid-template baseline")
    readiness: dict[str, Any] = {
        "policy_version": 3, "requested": release,
        "quality_metrics": {"delivered_parts_exact_rate": exact_rate,
                            "part_recall": part_recall, "flare_class_recall": flare_recall,
                            "fixed_template_macro_f1": baseline_f1},
        "automated_passed": not reasons, "blocking_reasons": reasons,
        "unique_image_hashes": unique_images,
        "required_scene_groups": {key: sorted(value) for key, value in required_groups.items()},
        "release_approved": False,
        "manual_checks_required": ["image authenticity and scene/label review",
                                   "rights evidence review", "physical crochet trials"],
    }
    if manifest.schema_version == 3:
        metrics_v4, blockers_v4 = _policy_v4_preview(manifest, totals.case_reports, runner)
        readiness["policy_version"] = 4
        readiness["policy_status"] = "candidate_preview_not_adopted"
        readiness["v3_criteria_met"] = readiness["automated_passed"]
        readiness["quality_metrics"].update(metrics_v4)
        reasons.extend(blockers_v4)
        if not release:
            reasons.append("v4 preview readiness requires strict evaluation")
        readiness["preview_blocking_reasons"] = list(reasons)
        readiness["preview_automated_passed"] = not reasons
        # A candidate pass is experimental evidence, not an adopted release gate.
        # Existing release consumers must remain fail-closed.
        reasons.append("policy v4 preview has not been adopted for release evidence")
        readiness["automated_passed"] = False
        readiness["manual_checks_required"].append(
            "work grouping, near-duplicate and development inventory review; "
            "quantity and palette truth review"
        )
    return {
        "report_schema_version": (PREVIEW_REPORT_SCHEMA_VERSION if manifest.schema_version == 3
                                  else REPORT_SCHEMA_VERSION),
        "generated_at": datetime.now(UTC).isoformat(),
        "application_version": _application_version(),
        "evaluator": {
            "mode": "custom_runner" if runner is not None else "local_vision",
            "python": platform.python_version(),
            "network_images_sent": False,
            # 默认运行器按产品默认的头身比例风格生成；自定义运行器自行决定
            "proportion_style": None if runner is not None else DEFAULT_PROPORTION_STYLE,
            "part_selection": None if runner is not None else "automatic_contour_candidates",
        },
        "release_readiness": readiness,
        "dataset": manifest.dataset.model_dump(mode="json"),
        "thresholds": thresholds.model_dump(mode="json"),
        "summary": {
            "cases": len(totals.case_reports),
            "tag_counts": dict(sorted(totals.tag_counts.items())),
            "pipeline_errors": totals.pipeline_errors,
            "review_hint_metrics": _review_hint_metrics(totals.case_reports),
            "macro_part_f1": macro_part_f1,
            "case_pass_rate": case_pass_rate,
            "flare_labeled_cases": len(totals.flare_matches),
            "flare_accuracy": flare_accuracy,
            "color_labeled_cases": len(totals.color_matches),
            "color_top3_accuracy": color_top3_accuracy,
            "pattern_valid_rate": pattern_valid_rate,
            "crochetable_rate": crochetable_rate,
            "parade_export_rate": parade_export_rate,
            "parade_complete_rate": _mean(totals.parade_complete_values),
            "parade_syntax_rate": _mean(totals.parade_syntax_values),
            "passed": passed,
        },
        "cases": totals.case_reports,
    }


def evaluate_dataset(
    dataset_dir: str | Path,
    *,
    runner: EvaluationRunner | None = None,
    release: bool = False,
) -> dict[str, Any]:
    """Evaluate every frozen case and return a report without hiding failures."""
    _root, manifest, prepared = load_evaluation_dataset(dataset_dir)
    run_case = runner or _default_local_runner()
    thresholds = manifest.thresholds
    if release:
        floors = EvaluationThresholds(min_cases=30).model_dump()
        thresholds = EvaluationThresholds(**{
            key: max(value, floors[key]) for key, value in thresholds.model_dump().items()
        })
    totals = _EvaluationTotals()
    for case, image_path in prepared:
        _evaluate_case(case, image_path, run_case, thresholds, totals)
    return _evaluation_report(manifest, thresholds, totals, runner, release)


def write_evaluation_report(report: dict[str, Any], destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="crochet2pattern-eval",
        description="在授权真实照片集上运行本地、可审计的质量评测",
    )
    parser.add_argument("--dataset", required=True, help="含 eval_manifest.json 的数据集目录")
    strict_mode = parser.add_mutually_exclusive_group()
    strict_mode.add_argument("--release", action="store_true", help="检查现行发布策略的严格门槛")
    strict_mode.add_argument("--preview-v4", action="store_true",
                             help="严格评测候选策略v4，不作为发布通过证据")
    parser.add_argument("--out", help="JSON 报告路径；省略时输出到 stdout")
    parser.add_argument(
        "--allow-fail",
        action="store_true",
        help="指标未达阈值时仍返回状态码 0（报告中的 passed 仍为 false）",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = evaluate_dataset(args.dataset, release=args.release or args.preview_v4)
        if args.preview_v4 and (
            report["release_readiness"].get("policy_status") != "candidate_preview_not_adopted"
        ):
            raise EvaluationDatasetError("--preview-v4 requires a schema_version 3 manifest")
    except EvaluationDatasetError as exc:
        print(f"评测数据集无效: {exc}", file=sys.stderr)
        return 1
    if args.out:
        try:
            path = write_evaluation_report(report, args.out)
        except OSError as exc:
            print(f"无法写入评测报告: {exc}", file=sys.stderr)
            return 1
        print(f"评测报告: {path}", file=sys.stderr)
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    summary = report["summary"]
    print(
        f"评测完成: {summary['cases']} cases · macro F1={summary['macro_part_f1']} "
        f"· pass_rate={summary['case_pass_rate']} · passed={summary['passed']}",
        file=sys.stderr,
    )
    if args.preview_v4:
        readiness = report["release_readiness"]
        print(f"候选策略v4预览检查: {readiness['preview_automated_passed']} · "
              f"{'; '.join(readiness['preview_blocking_reasons'])}；不作为发布证据", file=sys.stderr)
        return 0 if readiness["preview_automated_passed"] else 2
    if args.release:
        readiness = report["release_readiness"]
        print(f"发布自动检查: {readiness['automated_passed']} · "
              f"{'; '.join(readiness['blocking_reasons'])}", file=sys.stderr)
        # --allow-fail is deliberately limited to development evaluations.
        return 0 if readiness["automated_passed"] else 2
    return 0 if summary["passed"] or args.allow_fail else 2


if __name__ == "__main__":
    raise SystemExit(main())
