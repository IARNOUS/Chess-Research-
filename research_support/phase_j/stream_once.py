"""Sequential verified compressed byte ranges; one ephemeral local chunk at a time."""
import sys,tempfile,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from range_archive import probe,check_plan,indices,download,verify,write
if __name__=='__main__':
    url='https://database.lichess.org/standard/lichess_db_standard_rated_2026-01.pgn.zst'
    plan=probe(url);check_plan(plan);write(Path(sys.argv[1]),plan)
    with tempfile.TemporaryDirectory(prefix='jan-range-') as temp:
        for i in indices(plan):
            d=Path(temp)/str(i)
            # range_archive.download emits progress to stdout; never contaminate the binary stream.
            import contextlib
            with contextlib.redirect_stdout(sys.stderr):download(plan,i,d)
            with verify(plan,i,d).open('rb') as f:shutil.copyfileobj(f,sys.stdout.buffer,1024*1024)
            sys.stdout.buffer.flush();shutil.rmtree(d)
