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
