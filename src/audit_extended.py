"""Compare fast parser to a legal-move PGN parser, independently."""
import csv, sys
from pathlib import Path
import chess.pgn
p=Path(sys.argv[1])
keys=["Event","WhiteTitle","BlackTitle","WhiteElo","BlackElo","TimeControl","Result","Termination"]
cols=["event","white_title","black_title","white_elo","black_elo","control","result","termination"]
n=0
with (p/"audit.pgn").open(encoding="utf-8") as f, (p/"audit.tsv").open() as a:
    for row in csv.DictReader(a,delimiter="\t"):
        g=chess.pgn.read_game(f)
        assert g is not None, f"missing PGN at {n}"
        assert not g.errors, (n,g.errors)
        for k,c in zip(keys,cols):
            assert g.headers.get(k,"")==row[c], (n,k,g.headers.get(k),row[c])
        assert sum(1 for _ in g.mainline_moves())==int(row["plies"]), (n,row)
        term=g.headers.get("Termination","").lower()
        result=g.headers.get("Result","")
        if term=="time forfeit":cause="clock"
        elif term!="normal":cause="other"
        elif result=="1/2-1/2":cause="board_draw"
        elif result not in ("1-0","0-1"):cause="unknown"
        else:cause="checkmate" if g.end().board().is_checkmate() else "normal_decisive_nonmate"
        assert row["cause"]==cause,(n,row,cause)
        n+=1
    assert chess.pgn.read_game(f) is None
assert n>0
print(f"Parser audit passed: {n} games")
(p/"audit_result.txt").write_text(f"Parser audit passed: {n} games\n")
