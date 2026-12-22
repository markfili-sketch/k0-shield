#!/bin/sh
# Data of other people for EXP-11 to EXP-13, at fixed versions. Nothing of it belongs in this repository.
set -eu
out=${1:?usage: external_data.sh FOLDER}
mkdir -p "$out"
get() {
    git init -q "$out/$3"
    git -C "$out/$3" fetch -q --depth 1 "https://github.com/$1" "$2"
    git -C "$out/$3" checkout -q FETCH_HEAD
}
get sayhitosandy/Rumour_Stance_Classification 8c38a2ea85cf7430559e51c297bc9b39f9be8138 rumoureval-mirror
mkdir -p "$out/rumoureval"
unzip -qn "$out/rumoureval-mirror/Dataset.zip" 'semeval2017*' test_label.json -d "$out/rumoureval"
get thunlp/Chinese_Rumor_Dataset c1178d8cfd4c245c296889a51fc252b17c9037c5 weibo
get nhabbash/truth-discovery cc1e0bc38c017632a480d6b247bc2e6ade146d79 books-mirror
ln -sfn books-mirror/data "$out/books"
# EXP-14: the complete PHEME data, version 2 on figshare (annotations CC BY).
mkdir -p "$out/pheme/raw"
curl -fsSL -o "$out/pheme/a.zip" https://ndownloader.figshare.com/articles/2068650/versions/2
unzip -qn "$out/pheme/a.zip" -d "$out/pheme/raw"
echo "2f43098bcaa3624afa73df25e236ac4c756b6eaf1e6008e1cf2441af78a70670  $out/pheme/raw/pheme-rumour-scheme-dataset.tar.bz2" | sha256sum -c -
tar xjf "$out/pheme/raw/pheme-rumour-scheme-dataset.tar.bz2" -C "$out/pheme/raw"
# EXP-15: 95 short answers of Clough and Stevenson with the label of how each was written.
curl -fsSL -o "$out/answers.zip" https://s3.amazonaws.com/video.udacity-data.com/topher/2019/January/5c4147f9_data/data.zip
echo "28a7b734b5b2d85a27c85c5da0885250831bfc6975902bc2b9c270cd21fb9ad3  $out/answers.zip" | sha256sum -c -
mkdir -p "$out/answers" && unzip -qn "$out/answers.zip" 'data/*' -d "$out/answers"
# EXP-16: COUNTER, licence CC BY-NC-SA 4.0.
curl -fsSL -o "$out/counter.parquet" https://huggingface.co/datasets/ucrelnlp/counter/resolve/9ab56bc4d2b1f1e4ec187b7c2c9e0b2bbfd66c92/default/train/0000.parquet
echo "177928cc99e15c1fde272328bcad487d0425e7d3fc0aeaa4483eae33414daefc  $out/counter.parquet" | sha256sum -c -
