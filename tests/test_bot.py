import json
from pathlib import Path
import unittest
from unittest.mock import patch
from kopru import film, yayin

class TestBot(unittest.TestCase):
    def test_sample(self):
        p=json.loads(Path("kopru/ornek.json").read_text())
        self.assertIs(p,film.validate(p))
        self.assertNotEqual(film.frame(p,0).tobytes(),film.frame(p,3).tobytes())
        for bad in [dict(p,cmd="invalid"),dict(p,layers=[]),dict(p,seconds=-1),
                    dict(p,layers=[dict(p["layers"][0],x=90000)]),dict(type="archive",index=0)]:
            with self.assertRaises(ValueError):
                film.validate(bad)

    def test_publish(self):
        origin="https://kare-telegram-hibrit.test.workers.dev"
        with patch.dict("os.environ",ACTIONS_ID_TOKEN_REQUEST_URL="https://example.org/job?x=1",ACTIONS_ID_TOKEN_REQUEST_TOKEN="mock"),patch.object(yayin,"build_opener") as opener:
            op=opener.return_value
            op.open.return_value.__enter__.return_value.read.side_effect=[b'{"value":"example"}',b"ok"]
            op.open.return_value.__enter__.return_value.status=200
            yayin.publish(origin,False)
            self.assertEqual(op.open.call_args.args[0].full_url,origin+"/error")
