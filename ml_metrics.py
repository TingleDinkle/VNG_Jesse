CLASSES     = [0, 1, 2]
CLASS_NAMES = {0: "Normal", 1: "Suspicious", 2: "Fraud"}


def _safe_div(num, denom, default=0.0):
    return num / denom if denom != 0 else default


def build_cm(y_true, y_pred, classes):
    n = len(classes)
    idx = {c: i for i, c in enumerate(classes)}
    cm = [[0] * n for _ in range(n)]
    for t, p in zip(y_true, y_pred):
        cm[idx[t]][idx[p]] += 1               # FIX A: was cm[idx[p]][idx[t]]
    return cm


def class_tpfpfn(cm, i):
    tp = cm[i][i]
    fp = sum(cm[r][i] for r in range(len(cm)) if r != i)
    fn = sum(cm[i][c] for c in range(len(cm[0])) if c != i)
    return tp, fp, fn


def prf1(tp, fp, fn):
    precision = _safe_div(tp, tp + fp)        # FIX B: was tp+fn
    recall    = _safe_div(tp, tp + fn)        # FIX C: was tp+fp
    f1 = _safe_div(2 * precision * recall,
                   precision + recall)        # FIX D: was unguarded division
    return precision, recall, f1


def accuracy(y_true, y_pred):
    correct = sum(t == p for t, p in zip(y_true, y_pred))
    return _safe_div(correct, len(y_true))    # FIX E: was _safe_div(correct, correct)


def macro_f1_score(y_true, y_pred, classes, cm):
    f1s = []
    for i, cls in enumerate(classes):
        # FIX F: removed "if cls not in pred_set: continue"
        tp, fp, fn = class_tpfpfn(cm, i)
        _, _, f1 = prf1(tp, fp, fn)
        f1s.append(f1)
    return _safe_div(sum(f1s), len(f1s))


def generate_report(y_true, y_pred):
    cm  = build_cm(y_true, y_pred, CLASSES)
    acc = accuracy(y_true, y_pred)
    mf1 = macro_f1_score(y_true, y_pred, CLASSES, cm)
    report = {"accuracy": round(acc, 4), "macro_f1": round(mf1, 4), "class_reports": {}}
    for i, cls in enumerate(CLASSES):
        tp, fp, fn = class_tpfpfn(cm, i)
        p, r, f1 = prf1(tp, fp, fn)
        report["class_reports"][CLASS_NAMES[cls]] = {
            "precision": round(p, 3), "recall": round(r, 3),
            "f1": round(f1, 3), "support": tp + fn
        }
    report["model_f1"] = report["class_reports"]["Fraud"]["f1"]
    return report


# ────────── Verification with the given confusion matrix ──────────
if __name__ == "__main__":
    # Reconstruct y_true and y_pred from the given confusion matrix
    #                    Pred Normal | Pred Suspicious | Pred Fraud
    # True Normal:          260     |      25         |     15
    # True Suspicious:       20     |      55         |     25
    # True Fraud:            10     |      15         |     75
    y_true = []
    y_pred = []
    cm_data = [
        (0, 0, 260), (0, 1, 25), (0, 2, 15),
        (1, 0, 20),  (1, 1, 55), (1, 2, 25),
        (2, 0, 10),  (2, 1, 15), (2, 2, 75),
    ]
    for true_cls, pred_cls, count in cm_data:
        y_true.extend([true_cls] * count)
        y_pred.extend([pred_cls] * count)

    report = generate_report(y_true, y_pred)

    print("Confusion Matrix Verification:")
    cm = build_cm(y_true, y_pred, CLASSES)
    for row in cm:
        print(f"  {row}")

    print(f"\nAccuracy:  {report['accuracy']}")
    print(f"Macro F1:  {report['macro_f1']}")
    print(f"Model F1:  {report['model_f1']}")

    print("\nPer-class metrics:")
    for name in ["Normal", "Suspicious", "Fraud"]:
        cr = report["class_reports"][name]
        print(f"  {name:12s}  P={cr['precision']:.3f}  R={cr['recall']:.3f}  "
              f"F1={cr['f1']:.3f}  support={cr['support']}")

    # Manual verification for Fraud
    print("\n--- Manual Fraud Verification ---")
    tp, fp, fn = 75, 40, 25
    P = tp / (tp + fp)
    R = tp / (tp + fn)
    F1 = 2 * P * R / (P + R)
    print(f"  TP={tp}, FP={fp}, FN={fn}")
    print(f"  Precision = {tp}/{tp+fp} = {P:.4f}")
    print(f"  Recall    = {tp}/{tp+fn} = {R:.4f}")
    print(f"  F1        = {F1:.4f}")
