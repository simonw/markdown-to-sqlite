import click
from pathlib import Path
import sqlite3
from sqlite_utils import Database
import hashlib
import markdown
import yamldown
from yaml import YAMLError


@click.command()
@click.version_option()
@click.argument("dbname", nargs=1)
@click.argument("table", nargs=1)
@click.argument("paths", type=click.Path(exists=True), nargs=-1, required=True)
def cli(paths, dbname, table):
    """
    Load markdown files into a SQLite database

    https://datasette.io/tools/markdown-to-sqlite
    """
    db = Database(dbname)
    md = markdown.Markdown()
    docs = []
    for path in paths:
        with open(path) as source:
            try:
                metadata, text = yamldown.load(source)
            except (TypeError, YAMLError):
                # Keep the original document when its front matter cannot be parsed.
                source.seek(0)
                text = source.read()
                metadata = {}
        doc = {
            "_id": hashlib.sha1(path.encode("utf8")).hexdigest(),
            "_path": path,
            "text": text,
            "html": md.reset().convert(text),
        }
        if isinstance(metadata, dict):
            doc.update(metadata)
        docs.append(doc)
    db[table].upsert_all(docs, pk="_id")
