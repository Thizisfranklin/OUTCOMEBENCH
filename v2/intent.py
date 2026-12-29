"""Train a three-way intent model and ship its sparse weights for local browser use."""
import json, re
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.pipeline import make_pipeline

def fit():
    train=json.loads(Path('v2/train.json').read_text())
    X,y=zip(*train)
    examples=json.loads(Path('data/questions.json').read_text())
    labels=['Duplicate','Pending','Refund']
    test=[(q,flow) for flow,qs in zip(labels,examples.values()) for q in qs]
    assert not {s.casefold().strip() for s in X} & {q.casefold().strip() for q,f in test}
    q,true=zip(*test)
    pipeline=make_pipeline(TfidfVectorizer(token_pattern='[a-z0-9]+',ngram_range=(1,2)),LogisticRegression(C=4,max_iter=1000))
    pipeline.fit(X,y)
    vec,clf=pipeline.steps[0][1],pipeline.steps[1][1]
    pred=pipeline.predict(q)
    metrics=dict(n_train=len(X),n_test=len(q),accuracy=accuracy_score(true,pred),macro_f1=f1_score(true,pred,average='macro'),
                 labels=clf.classes_.tolist(),matrix=confusion_matrix(true,pred,labels=clf.classes_).tolist())
    weights=dict(labels=clf.classes_.tolist(),bias=clf.intercept_.tolist(),
                 features={k:[round(vec.idf_[i],8),*clf.coef_[:,i].round(8).tolist()] for k,i in vec.vocabulary_.items()})
    Path('v2/intent.json').write_text(json.dumps(weights,separators=(',',':')))
    Path('v2/classification.json').write_text(json.dumps(metrics,indent=2))
    print(metrics)
    return pipeline

if __name__=='__main__':
    fit()
