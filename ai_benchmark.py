"""Benchmark reproduzível de evidências sintéticas; avaliação semântica humana."""
import argparse
import datetime as dt
import json
from pathlib import Path
import statistics
import ai_grc

GOLD = {
    "E02": {"IAM-01": "USR-DEMO-02: autorização administrativa com justificativa pendente.",
            "IAM-02": "USR-DEMO-03: vínculo encerrado e comprovação de revogação ausente."},
    "E03": {"BKP-01": "Resultados hipotéticos de restauração sem logs reais."},
    "E04": {"TRN-01": "Campanha de phishing: 32 de 40 concluíram; oito pendentes."}
}


def collect(engine, model=ai_grc.MODELS[0], consent=False, repeats=1):
    if engine not in ("rules","ollama","hybrid") or type(repeats) is not int or not 1<=repeats<=3:
        raise ValueError("Motor ou número de repetições inválido.")
    if engine in ("ollama","hybrid") and consent is not True:
        raise ValueError("Autorize explicitamente as chamadas locais.")
    rows=[]
    for i in range(1,repeats+1):
        for evidence, gold in GOLD.items():
            row={"case":evidence,"repeat":i,"expected":gold}
            try:
                report=ai_grc.analyze(evidence,engine,model,consent=consent)
                row.update(status="ok",report=report,
                           labels=[None for _ in report["result"]["findings"]])
                if engine=="hybrid":
                    row["recommendation_reviews"]=[None for _ in report["result"]["findings"]]
            except (ValueError,OSError,ai_grc.http.client.HTTPException) as exc:
                row.update(status="error",error_type=type(exc).__name__,error_code=getattr(exc,"code", "LOCAL_TIMEOUT" if isinstance(exc,TimeoutError) else "LOCAL_CONNECTION" if isinstance(exc,(OSError,ai_grc.http.client.HTTPException)) else "LOCAL_OR_VALIDATION_ERROR"))
            rows.append(row)
    return {"schema_version":1,"created_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
            "engine":engine,"model":model if engine in ("ollama","hybrid") else None,
            "repeats":repeats,"rows":rows}


def baseline():
    data=collect("rules")
    # Correspondências explícitas da baseline conhecida, não inferência LLM.
    labels={"E02":["IAM-01","IAM-02"],"E03":["BKP-01"],"E04":["TRN-01"]}
    for row in data["rows"]:
        if row["status"]=="ok":
            row["labels"]=labels[row["case"]]
    data["review_method"]="Mapeamento determinístico dos exemplos versionados"
    return data


def score(data):
    if data.get("schema_version")!=1 or data.get("engine") not in ("rules","ollama","hybrid"):
        raise ValueError("Formato de benchmark inválido.")
    repeats=data.get("repeats")
    if type(repeats) is not int or not 1<=repeats<=3:
        raise ValueError("Repetições inválidas.")
    rows=data.get("rows")
    if not isinstance(rows,list) or len(rows)!=len(GOLD)*repeats:
        raise ValueError("Casos incompletos.")
    seen=set()
    tp=fp=fn=errors=pending=0
    latencies=[]
    tokens=[]
    rec_accepted=rec_rejected=rec_pending=0
    for row in rows:
        case=row.get("case")
        repeat=row.get("repeat")
        if case not in GOLD or type(repeat) is not int or not 1<=repeat<=repeats or (case,repeat) in seen:
            raise ValueError("Caso inválido ou duplicado.")
        seen.add((case,repeat))
        if row.get("expected")!=GOLD[case]:
            raise ValueError("Referência de avaliação divergente.")
        if row.get("status")=="error":
            errors+=1
            fn+=len(GOLD[case])
            continue
        if row.get("status")!="ok":
            raise ValueError("Status inválido.")
        report=row["report"]
        fixture=ai_grc.load_fixture(case)
        if report.get("evidence_id")!=case or report.get("evidence_sha256")!=fixture["sha256"]:
            raise ValueError("Evidência divergente; refaça o benchmark.")
        findings=ai_grc.validate(report["result"],fixture["source"])["findings"]
        labels=row.get("labels")
        if not isinstance(labels,list) or len(labels)!=len(findings):
            raise ValueError("Uma classificação por achado é obrigatória.")
        if any(x is not None and x not in (*GOLD[case],"FP") for x in labels):
            raise ValueError("Classificação desconhecida.")
        if data["engine"]=="hybrid":
            reviews=row.get("recommendation_reviews")
            if not isinstance(reviews,list) or len(reviews)!=len(findings) or any(x not in (None,"accept","reject") for x in reviews):
                raise ValueError("Classificação de recomendações inválida.")
            rec_accepted+=reviews.count("accept")
            rec_rejected+=reviews.count("reject")
            rec_pending+=reviews.count(None)
        latencies.append(report["elapsed_ms"])
        usage=report.get("usage") or {}
        if "prompt_eval_count" in usage and "eval_count" in usage:
            tokens.append(usage["prompt_eval_count"]+usage["eval_count"])
        if any(x is None for x in labels):
            pending+=1
            continue
        matched=set(x for x in labels if x!="FP")
        tp+=len(matched)
        fp+=len(labels)-len(matched)
        fn+=len(set(GOLD[case])-matched)
    complete=pending==0
    ratio=lambda n,d: n/d if d else None
    return {"review_complete":complete,"pending_cases":pending,"failed_calls":errors,
            "cases":len(rows),"valid_response_rate":ratio(len(rows)-errors,len(rows)),
            "tp":tp if complete else None,"fp":fp if complete else None,"fn":fn if complete else None,
            "precision":ratio(tp,tp+fp) if complete else None,
            "recall":ratio(tp,tp+fn) if complete else None,
            "f1":ratio(2*tp,2*tp+fp+fn) if complete else None,
            "median_latency_ms":statistics.median(latencies) if latencies else None,
            "total_reported_tokens":sum(tokens) if tokens else None,
            **({"fact_origin":"rules","recommendation_origin":"llm_selection",
                "recommendations_accepted":rec_accepted,"recommendations_rejected":rec_rejected,
                "recommendations_pending":rec_pending,
                "recommendation_acceptance":ratio(rec_accepted,rec_accepted+rec_rejected) if rec_pending==0 else None}
               if data["engine"]=="hybrid" else {})}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest="command",required=True)
    run=commands.add_parser("run")
    run.add_argument("--engine",choices=("rules","ollama","hybrid"),required=True)
    run.add_argument("--model",choices=ai_grc.MODELS,default=ai_grc.MODELS[0])
    run.add_argument("--consent-local",action="store_true")
    run.add_argument("--repeats",type=int,choices=(1,2,3),default=1)
    run.add_argument("--out",type=Path,required=True)
    review=commands.add_parser("score")
    review.add_argument("file",type=Path)
    args=parser.parse_args()
    if args.command=="run":
        data=baseline() if args.engine=="rules" and args.repeats==1 else collect(args.engine,args.model,args.consent_local,args.repeats)
        # Exclusive creation avoids overwriting earlier results.
        with args.out.open("x",encoding="utf-8") as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
            f.write("\n")
        print(json.dumps(score(data),ensure_ascii=False,indent=2))
    else:
        print(json.dumps(score(json.loads(args.file.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
