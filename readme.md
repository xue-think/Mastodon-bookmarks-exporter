# Mastodon bookmarks extractor


自用的毛象书签下载工具。

下载毛象备份，把 `bookmarks.json` 放到脚本目录下，然后运行：

```
python mbd_json_to_csv.py bookmarks.json
```

生成 `output/bookmarks.csv`.

运行：

```
python mbd_csv_to_jsonl.py output/bookmarks.csv 
```

可能需要等待一段时间，生成 `output/bookmarks.jsonl`.


运行：

```
python mbd_jsonl_to_html.py output/bookmarks.jsonl
```

所有公开的书签会下载，生成 `html/pages_*.html`

`mbd_csv_to_jsonl.py ` 和 `mbd_jsonl_to_html.py ` 里都有可以更改的参数， `python mbd_jsonl_to_html.py  -h` 查看。

更多更具体，比如 html to pdf，查看 [毛象书签下载](https://xue-think.github.io/posts/2026-02-10-tools/)
