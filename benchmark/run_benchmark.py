"""Roda o CodeGuard contra o corpus externo em benchmark/sources/ e compara
com o gabarito manual em benchmark/ground_truth.json.

Uso:
    python benchmark/run_benchmark.py

Não executa nenhum código baixado — apenas lê os arquivos como texto e passa
pelo motor de regras (engine.scanner), exatamente como a interface web faz.
"""
import json
import os
import sys

BENCHMARK_DIR = os.path.dirname(os.path.abspath(__file__))
CODEGUARD_DIR = os.path.dirname(BENCHMARK_DIR)
sys.path.insert(0, CODEGUARD_DIR)

from engine.scanner import scan_source  # noqa: E402

SOURCES_DIR = os.path.join(BENCHMARK_DIR, "sources")
GROUND_TRUTH_PATH = os.path.join(BENCHMARK_DIR, "ground_truth.json")


def load_ground_truth():
    with open(GROUND_TRUTH_PATH, encoding="utf-8") as f:
        return json.load(f)["files"]


def evaluate_file(entry):
    rel_path = entry["path"]
    full_path = os.path.join(SOURCES_DIR, rel_path)
    with open(full_path, encoding="utf-8") as f:
        content = f.read()

    findings = scan_source(rel_path, content)
    actual_rules = {f.rule_id for f in findings}
    expected = set(entry.get("expected", []))
    expected_fp = set(entry.get("expected_false_positives", []))
    known_gaps = entry.get("known_gaps", [])

    true_positives = expected & actual_rules
    false_negatives = expected - actual_rules
    extra = actual_rules - expected
    documented_fp = extra & expected_fp
    undocumented = extra - expected_fp

    precision_violations = []
    safe_ranges = entry.get("safe_line_ranges", {})
    for rule_id, ranges in safe_ranges.items():
        for finding in findings:
            if finding.rule_id != rule_id:
                continue
            for start, end in ranges:
                if start <= finding.line_number <= end:
                    precision_violations.append(
                        f"{rule_id} em {rel_path}:{finding.line_number} "
                        f"(dentro do intervalo seguro declarado {start}-{end})"
                    )

    return {
        "path": rel_path,
        "expected": sorted(expected),
        "found": sorted(actual_rules),
        "true_positives": sorted(true_positives),
        "false_negatives": sorted(false_negatives),
        "documented_false_positives": sorted(documented_fp),
        "undocumented_extra_findings": sorted(undocumented),
        "known_gaps": known_gaps,
        "precision_violations": precision_violations,
        "finding_count": len(findings),
    }


def main():
    entries = load_ground_truth()
    results = [evaluate_file(e) for e in entries]

    total_expected = sum(len(r["expected"]) for r in results)
    total_tp = sum(len(r["true_positives"]) for r in results)
    total_fn = sum(len(r["false_negatives"]) for r in results)
    total_undocumented = sum(len(r["undocumented_extra_findings"]) for r in results)
    total_precision_violations = sum(len(r["precision_violations"]) for r in results)

    print(f"Arquivos avaliados: {len(results)}")
    print(f"Ocorrências esperadas (recall): {total_tp}/{total_expected} detectadas")
    print(f"Falsos negativos (regra esperada e não encontrada): {total_fn}")
    print(f"Achados extras SEM documentação (possível bug real): {total_undocumented}")
    print(f"Violações de precisão (achado dentro de trecho declarado seguro): {total_precision_violations}")
    print()

    for r in results:
        if r["false_negatives"] or r["undocumented_extra_findings"] or r["precision_violations"]:
            print(f"--- {r['path']} ---")
            if r["false_negatives"]:
                print(f"  FALSO NEGATIVO: esperava {r['false_negatives']} e não encontrou")
            if r["undocumented_extra_findings"]:
                print(f"  ACHADO NÃO DOCUMENTADO: {r['undocumented_extra_findings']} (revisar: bug ou atualizar gabarito)")
            if r["precision_violations"]:
                for v in r["precision_violations"]:
                    print(f"  VIOLAÇÃO DE PRECISÃO: {v}")

    output_path = os.path.join(BENCHMARK_DIR, "results.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "summary": {
                    "files_evaluated": len(results),
                    "expected_total": total_expected,
                    "true_positives_total": total_tp,
                    "false_negatives_total": total_fn,
                    "undocumented_extra_total": total_undocumented,
                    "precision_violations_total": total_precision_violations,
                },
                "results": results,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )
    print(f"\nResultado detalhado salvo em {output_path}")


if __name__ == "__main__":
    main()
