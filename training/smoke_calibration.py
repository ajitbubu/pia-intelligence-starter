"""Synthetic demonstration of train/calibration/test separation, not accuracy evidence."""
from training.train_confidence import train

def main():
    rows=[]
    for split in ("train","calibrate","test"):
        for i in range(24):
            # Toy numeric values only; actual features and SME labels must be approved.
            correct=i%2
            rows.append({"split":split,"lineage":f"{split}-{i}",
                         "features":[0.8 if correct else 0.2,(i%5)/5],
                         "correct":correct})
    _,metrics=train(rows)
    assert metrics["test_n"]==24 and 0<=metrics["brier"]<=1
    print("Synthetic logistic calibration smoke: passed (not production metric)")
if __name__=="__main__": main()
