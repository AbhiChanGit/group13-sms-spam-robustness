## super_sms.csv
- Source: https://www.kaggle.com/datasets/jayaprakashpondy/super-sms
- Licence: CC0: Public Domain
- Original rows: 67008. Dropped: 0 empty, 22 exact duplicates, 4156 messages that also appear in the UCI data.
- Kept: 62830 messages, 25746 spam (y=1; "smishing" counted as spam where present), 37084 ham.
- Columns: text,y (y=1 spam). Built from the uploaded file super_sms_dataset.csv.

### Results (drift test: models trained on UCI 2011, tested clean on this dataset)
Produced by `python code/evaluate.py --test data/drift/super_sms.csv`; every number below is from `results/external_super_sms.csv`. Sorted by F1 drop, largest first. F1 (UCI) is the model's F1 on the UCI test split; F1 (drift) is on this dataset; drop = F1 (UCI) minus F1 (drift).

| Model | F1 (UCI) | F1 (drift) | F1 drop | Recall | Precision | FPR |
|---|---|---|---|---|---|---|
| charcnn | 0.938 | 0.542 | 0.396 | 0.375 | 0.975 | 0.0066 |
| svm_char_norm | 0.969 | 0.582 | 0.387 | 0.412 | 0.994 | 0.0019 |
| svm_char | 0.969 | 0.586 | 0.383 | 0.415 | 0.994 | 0.0018 |
| charcnn_aug | 0.938 | 0.584 | 0.355 | 0.416 | 0.976 | 0.0073 |
| svm_word | 0.930 | 0.644 | 0.286 | 0.480 | 0.981 | 0.0065 |
| svm_word_norm | 0.930 | 0.645 | 0.286 | 0.480 | 0.981 | 0.0065 |
| lr_word | 0.927 | 0.715 | 0.212 | 0.565 | 0.975 | 0.0101 |
| distilbert_aug | 0.968 | 0.778 | 0.190 | 0.638 | 0.997 | 0.0012 |
| nb_word | 0.921 | 0.741 | 0.180 | 0.594 | 0.986 | 0.0060 |
| distilbert_aug_norm | 0.974 | 0.862 | 0.112 | 0.760 | 0.996 | 0.0023 |
| distilbert | 0.974 | 0.909 | 0.066 | 0.837 | 0.994 | 0.0037 |
| fusion | 0.969 | 0.907 | 0.061 | 0.835 | 0.993 | 0.0040 |
| fusion_aug | 0.957 | 0.901 | 0.056 | 0.824 | 0.994 | 0.0037 |
| distilbert_norm | 0.963 | 0.916 | 0.048 | 0.850 | 0.992 | 0.0047 |

What the table shows:
- Every one of the 14 models loses F1 on the newer data. The largest drop is charcnn (0.938 to 0.542, drop 0.396); the smallest is distilbert_norm (drop 0.048).
- The loss is almost all missed spam, not blocked ham: precision stays at or above 0.975 and FPR at or below 0.0101 for every model, while recall falls to between 0.375 and 0.850.
- The DistilBERT-based models (distilbert, distilbert_norm, distilbert_aug, distilbert_aug_norm, fusion, fusion_aug) have F1 between 0.778 and 0.916. The classical and CharCNN models range from 0.542 to 0.741.

Caveats:
- This dataset is 41% spam (25746 of 62830); the UCI test split is 12.6% spam (98 of 776), so recall and F1 are not measured on the same class mix. Compare models with each other, not the absolute drop with an earlier result.
- Each model is a single training run (seed 42), retrained on a GPU, so small differences between close models are noise. The ordering of models within a few points of each other should not be over-read.
- The labels come from the dataset as published and were not checked by hand.
