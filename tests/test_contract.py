"""PR-RE-1 验收测试：Schema、状态机、追溯、幂等、错误码与持久化。"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

# 使本测试可从 Skill 根目录直接运行：python -m unittest discover -s tests -v
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from pfc_re import (
    SCHEMA_VERSION,
    Analysis,
    ContractError,
    Dataset,
    Decision,
    Evidence,
    Experiment,
    FieldSpec,
    FileRef,
    Finding,
    FindingStatus,
    Hypothesis,
    HypothesisStatus,
    ModelVersion,
    ResearchLedger,
    ResearchProject,
    ResearchQuestion,
    Run,
    Validation,
    VerificationStatus,
    new_id,
    object_from_dict,
)
from pfc_re.enums import ConfidenceLevel, EvidenceDirection
from pfc_re.errors import ErrorCode
from pfc_re.validation import (
    assert_no_fake_pass,
    check_status_transition,
    validate_object,
)


def make_chain() -> dict:
    project = ResearchProject(id=new_id("proj"), project_id="proj_demo", name="单轴压缩验证")
    question = ResearchQuestion(
        id=new_id("rq"),
        project_id=project.project_id,
        statement="模型能否再现峰值强度？",
    )
    hypothesis = Hypothesis(
        id=new_id("hyp"), project_id=project.project_id,
        statement="参数集 A 在给定围压下能再现峰值强度",
        rationale="既有实验参考", scope="2D 单轴压缩，围压 0 MPa",
        observables=["peak_strength"], acceptance_criteria=["误差 <= 10%"],
        falsification_criteria=["误差 > 20%"], assumptions=["颗粒为圆形"],
    )
    experiment = Experiment(
        id=new_id("exp"), project_id=project.project_id,
        question_ref=question.id, hypothesis_ref=hypothesis.id,
        model_version_ref="", design="单轴压缩，加载速率 0.01",
        conditions={"confinement_mpa": 0.0},
    )
    model_version = ModelVersion(
        id=new_id("mv"), project_id=project.project_id,
        experiment_ref=experiment.id, model_script_ref="models/ucs.dat",
        script_hash="a" * 64, pfc_version="9.0.5", dimension="2D",
        parameters={"pb_ten": 10.0, "pb_coh": 10.0},
    )
    experiment.model_version_ref = model_version.id
    run = Run(
        id=new_id("run"), project_id=project.project_id,
        experiment_ref=experiment.id, model_version_ref=model_version.id,
        pfc_version="9.0.5", dimension="2D", seed=42,
        started_at="2026-11-27T00:00:00+00:00",
        ended_at="2026-11-27T00:10:00+00:00",
        termination_reason="cycle_limit",
        output_files=[FileRef(path="runs/r1/history.csv", size_bytes=1024, sha256="b" * 64)],
    )
    dataset = Dataset(
        id=new_id("ds"), project_id=project.project_id, run_ref=run.id,
        kind="raw",
        fields=[FieldSpec(name="strain", unit="1", dimension="dimensionless")],
        time_base="cycle", sampling_interval="10",
        file_ref=FileRef(path="runs/r1/history.csv", sha256="b" * 64),
        row_count=100,
    )
    analysis = Analysis(
        id=new_id("an"), project_id=project.project_id,
        dataset_refs=[dataset.id], method="peak_finder", algorithm_version="1.0.0",
        metrics={"peak_strength_mpa": 12.0},
        verification_status=VerificationStatus.NOT_RUN.value,
    )
    evidence = Evidence(
        id=new_id("ev"), project_id=project.project_id,
        source_type="ANALYSIS", source_ref=analysis.id, source_version="1",
        direction=EvidenceDirection.SUPPORTS.value,
        location="runs/r1/analysis.json", claim="峰值强度指标已计算",
    )
    finding = Finding(
        id=new_id("find"), project_id=project.project_id,
        hypothesis_ref=hypothesis.id,
        statement="当前参数集在给定范围内可再现峰值强度",
        evidence_refs=[evidence.id], experiment_refs=[experiment.id],
        run_refs=[run.id], dataset_refs=[dataset.id], analysis_refs=[analysis.id],
        scope="2D 单轴压缩，围压 0 MPa", uncertainty="单次运行",
        limitations="未做独立验证", confidence_level=ConfidenceLevel.E1.value,
    )
    validation = Validation(
        id=new_id("val"), project_id=project.project_id,
        target_ref=finding.id, criterion="误差 <= 10%", method="absolute_error",
        observed="8%", result=VerificationStatus.NOT_RUN.value,
        scope="2D 单轴压缩", limitations="无独立实验数据",
    )
    decision = Decision(
        id=new_id("dec"), project_id=project.project_id,
        trigger_refs=[finding.id, validation.id],
        action="ADD_REPLICATES", reason="证据等级 E1，未排除随机性",
        question_to_verify="不同随机种子下峰值强度是否稳定？",
        pass_criteria=["3 次重复标准差 <= 5%"], fail_criteria=["标准差 > 5%"],
        human_approval_required=True,
    )
    return {
        "project": project, "question": question, "hypothesis": hypothesis,
        "experiment": experiment, "model_version": model_version, "run": run,
        "dataset": dataset, "analysis": analysis, "evidence": evidence,
        "finding": finding, "validation": validation, "decision": decision,
    }


class SchemaTests(unittest.TestCase):
    def test_all_objects_valid(self):
        for obj in make_chain().values():
            with self.subTest(obj=obj.object_type):
                self.assertEqual(validate_object(obj), [])

    def test_id_prefixes(self):
        chain = make_chain()
        expected = {
            "project": "proj_", "hypothesis": "hyp_", "run": "run_",
            "dataset": "ds_", "finding": "find_", "decision": "dec_",
        }
        for key, prefix in expected.items():
            self.assertTrue(chain[key].id.startswith(prefix))

    def test_missing_falsification_criteria_rejected(self):
        hypothesis = make_chain()["hypothesis"]
        hypothesis.falsification_criteria = []
        issues = validate_object(hypothesis)
        self.assertTrue(any("falsification_criteria" in i.field for i in issues))

    def test_run_without_file_hash_rejected(self):
        run = make_chain()["run"]
        run.output_files[0].sha256 = ""
        issues = validate_object(run)
        self.assertTrue(any("sha256" in i.field for i in issues))

    def test_dataset_requires_unit_and_file_ref(self):
        dataset = make_chain()["dataset"]
        dataset.fields[0].unit = ""
        dataset.file_ref = None
        issues = validate_object(dataset)
        fields = {i.field for i in issues}
        self.assertIn("fields[0].unit", fields)
        self.assertIn("file_ref", fields)

    def test_finding_without_evidence_rejected(self):
        finding = make_chain()["finding"]
        finding.evidence_refs = []
        self.assertTrue(any(i.field == "evidence_refs" for i in validate_object(finding)))

    def test_decision_without_criteria_rejected(self):
        decision = make_chain()["decision"]
        decision.pass_criteria = []
        self.assertTrue(any(i.field == "pass_criteria" for i in validate_object(decision)))

    def test_hash_mismatch_detected(self):
        run = make_chain()["run"].seal()
        run.termination_reason = "manual_stop"
        issues = validate_object(run)
        self.assertTrue(any(i.code == ErrorCode.HASH_MISMATCH for i in issues))

    def test_unsupported_schema_version_rejected(self):
        project = make_chain()["project"]
        project.schema_version = "0.0.1"
        self.assertTrue(any(i.code == ErrorCode.UNSUPPORTED_SCHEMA_VERSION for i in validate_object(project)))

    def test_unknown_object_type_rejected(self):
        with self.assertRaises(ValueError):
            object_from_dict({"object_type": "Unknown", "id": "x_1"})

    def test_confidence_levels_defined(self):
        self.assertEqual([c.value for c in ConfidenceLevel], ["E0", "E1", "E2", "E3", "E4"])


class StateMachineTests(unittest.TestCase):
    def test_finding_happy_path(self):
        for old, new in [
            (FindingStatus.OPEN, FindingStatus.REVIEWED),
            (FindingStatus.REVIEWED, FindingStatus.ACTIONED),
            (FindingStatus.ACTIONED, FindingStatus.VERIFIED),
        ]:
            check_status_transition("Finding", old.value, new.value)

    def test_finding_cannot_skip_states(self):
        with self.assertRaises(ContractError) as ctx:
            check_status_transition("Finding", "OPEN", "VERIFIED")
        self.assertEqual(ctx.exception.code, ErrorCode.INVALID_TRANSITION)

    def test_hypothesis_transition(self):
        check_status_transition("Hypothesis", HypothesisStatus.ACTIVE.value, HypothesisStatus.SUPPORTED.value)
        with self.assertRaises(ContractError):
            check_status_transition("Hypothesis", HypothesisStatus.DRAFT.value, HypothesisStatus.SUPPORTED.value)

    def test_unknown_cannot_become_pass(self):
        with self.assertRaises(ContractError) as ctx:
            assert_no_fake_pass(VerificationStatus.UNKNOWN.value, VerificationStatus.PASS.value)
        self.assertEqual(ctx.exception.code, ErrorCode.FAKE_PASS)
        for status in ("NOT_RUN", "WARNING", "NOT_APPLICABLE"):
            with self.subTest(status=status), self.assertRaises(ContractError):
                assert_no_fake_pass(status, VerificationStatus.PASS.value)

    def test_fail_can_become_pass_only_with_evidence(self):
        # 状态机本身不提供自动升级；这里只验证 FAIL->PASS 不被禁止（需外部证据）。
        assert_no_fake_pass(VerificationStatus.FAIL.value, VerificationStatus.PASS.value)


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.chain = make_chain()
        self.ledger = ResearchLedger()

    def _populate(self):
        for key in (
            "project", "question", "hypothesis", "experiment", "model_version",
            "run", "dataset", "analysis", "evidence", "finding", "validation", "decision",
        ):
            self.ledger.add(self.chain[key])
        return self.ledger

    def test_add_get_list(self):
        ledger = self._populate()
        self.assertEqual(ledger.get(self.chain["run"].id).object_type, "Run")
        self.assertEqual(len(ledger.list("Run")), 1)
        self.assertEqual(len(ledger.list(project_id="proj_demo")), 12)

    def test_duplicate_id(self):
        self.ledger.add(self.chain["project"])
        with self.assertRaises(ContractError) as ctx:
            self.ledger.add(self.chain["project"])
        self.assertEqual(ctx.exception.code, ErrorCode.DUPLICATE_ID)

    def test_idempotent_add(self):
        project = self.chain["project"]
        first = self.ledger.add(project, dedupe_key="proj-demo")
        second = self.ledger.add(
            ResearchProject.from_dict(project.to_dict()), dedupe_key="proj-demo"
        )
        self.assertIs(first, second)
        self.assertEqual(len(self.ledger.list("ResearchProject")), 1)
        self.assertTrue(any(e["action"] == "ADD_IDEMPOTENT_HIT" for e in self.ledger.audit_log))

    def test_idempotency_conflict(self):
        self.ledger.add(self.chain["project"], dedupe_key="shared")
        with self.assertRaises(ContractError) as ctx:
            self.ledger.add(self.chain["question"], dedupe_key="shared")
        self.assertEqual(ctx.exception.code, ErrorCode.IDEMPOTENCY_CONFLICT)

    def test_version_increment_and_history(self):
        ledger = self._populate()
        finding_id = self.chain["finding"].id
        updated = ledger.update(finding_id, {"status": "REVIEWED"})
        self.assertEqual(updated.version, 2)
        self.assertEqual(ledger.get_version(finding_id, 1)["status"], "OPEN")
        self.assertEqual(ledger.get(finding_id).status, "REVIEWED")

    def test_version_conflict(self):
        ledger = self._populate()
        with self.assertRaises(ContractError) as ctx:
            ledger.update(self.chain["finding"].id, {"status": "REVIEWED"}, expected_version=99)
        self.assertEqual(ctx.exception.code, ErrorCode.VERSION_CONFLICT)

    def test_update_rejects_illegal_transition(self):
        ledger = self._populate()
        with self.assertRaises(ContractError) as ctx:
            ledger.update(self.chain["finding"].id, {"status": "VERIFIED"})
        self.assertEqual(ctx.exception.code, ErrorCode.INVALID_TRANSITION)

    def test_update_rejects_fake_pass(self):
        ledger = self._populate()
        with self.assertRaises(ContractError) as ctx:
            ledger.update(self.chain["validation"].id, {"result": "PASS"})
        self.assertEqual(ctx.exception.code, ErrorCode.FAKE_PASS)

    def test_reference_integrity(self):
        ledger = self._populate()
        self.assertEqual(ledger.validate_all(), [])
        dataset = ledger.get(self.chain["dataset"].id)
        ledger.update(dataset.id, {"run_ref": "run_missing"})
        issues = ledger.validate_all()
        self.assertTrue(any(i.code == ErrorCode.INVALID_REFERENCE for i in issues))

    def test_provenance_recorded(self):
        ledger = self._populate()
        prov = ledger.add_provenance(
            self.chain["run"].id, self.chain["dataset"].id, "GENERATED",
            note="仿真产出数据", project_id="proj_demo",
        )
        self.assertEqual(prov.relation, "GENERATED")
        self.assertEqual(len(ledger.list("Provenance")), 1)

    def test_json_roundtrip(self):
        ledger = self._populate()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.json"
            ledger.save(path)
            restored = ResearchLedger(path)
            self.assertEqual(len(restored.list()), 12)
            self.assertEqual(restored.get(self.chain["finding"].id).status, "OPEN")
            self.assertEqual(restored.to_dict()["schema_version"], SCHEMA_VERSION)

    def test_migration_registered_and_missing(self):
        ledger = ResearchLedger()
        with self.assertRaises(ContractError) as ctx:
            ledger.migrate_payload({"schema_version": "0.9.0"})
        self.assertEqual(ctx.exception.code, ErrorCode.MIGRATION_REQUIRED)

        def upgrade(payload):
            payload["schema_version"] = SCHEMA_VERSION
            return payload

        ledger.register_migration("0.9.0", SCHEMA_VERSION, upgrade)
        migrated = ledger.migrate_payload({"schema_version": "0.9.0"})
        self.assertEqual(migrated["schema_version"], SCHEMA_VERSION)

    def test_audit_log_is_append_only(self):
        ledger = self._populate()
        before = len(ledger.audit_log)
        ledger.audit_log.clear()
        self.assertEqual(len(ledger.audit_log), before)
        self.assertTrue(all(e.get("action") in {"ADD", "UPDATE", "ADD_IDEMPOTENT_HIT"} for e in ledger.audit_log))


if __name__ == "__main__":
    unittest.main()
