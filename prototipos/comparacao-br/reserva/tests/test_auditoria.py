"""O leitor só precisa da biblioteca padrão para auditar os dados baixados."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from reserva import conferir


class Auditoria(unittest.TestCase):
    def test_estoque_fisico_rejeita_lote_sem_origem(self):
        x = dict(
            day=179,
            code="01922",
            opening=3.0,
            received=0.7,
            due=1.0,
            lost=0.3,
            floor=0.8,
            extra=0.1,
            stock=2.8,
            held=2.8,
            waste=0.0,
            shortage=0.0,
        )
        conferir.check_day(x)
        for bad in [
            dict(stock=2.95),
            dict(held=2.91),
            dict(received=1.0),
            dict(lost=-1),
            dict(opening=float("nan")),
            dict(shortage=1.0),
            dict(floor=0.7, extra=0.2),
        ]:
            with self.assertRaises(ValueError):
                conferir.check_day(dict(x, **bad))

    def test_conta_de_trabalho_e_de_grupos(self):
        x = dict(
            case="teste",
            cap=95,
            service=85.0,
            effort=95.0,
            service20=70.0,
            delta=9.0,
            labor_per_service=94 / 85,
            group1=70.0,
            group2=80.0,
            group3=85.0,
            group4=92.0,
            group5=98.0,
            error=0.0,
            cash_error=0.0,
            d20_60=3.0,
            d20_full=1.0,
            service20_60=70.0,
            service_60=84.0,
            deficit_days=5,
            first_deficit=21,
        )
        conferir.check_score(x, 900)
        for bad in [
            dict(delta=-9.0),
            dict(group3=81.0),
            dict(service20=75.0),
            dict(service_60=101.0),
            dict(cap=90),
            dict(cash_error=0.002),
            dict(d20_60=float("inf")),
        ]:
            with self.assertRaises(ValueError):
                conferir.check_score(dict(x, **bad), 900)

    def test_manifesto_cobre_exatamente_a_lista_de_arquivos(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dados").mkdir()
            for f in conferir.FILES:
                (root / f).write_bytes(b"abc\n")
            conferir.sign(root)
            conferir.verify(root)
            original = (root / "SHA256SUMS").read_bytes()
            (root / "SHA256SUMS").write_bytes(original.split(b"\n", 1)[-1])
            with self.assertRaises(ValueError):
                conferir.verify(root)
            (root / "SHA256SUMS").write_bytes(original)
            (root / "painel.html").write_bytes(b"abcd\n")
            with self.assertRaises(ValueError):
                conferir.verify(root)

    def test_perfil_mensal_impede_transferir_horas_entre_meses(self):
        a = [dict(month=i, limit=940.0, used=930.0) for i in range(1, 31)]
        conferir.check_profile(a, 94.0, 93.0)
        with self.assertRaises(ValueError):
            conferir.check_profile(a[1:] + a[1:2], 94.0, 93.0)
        a[0]["used"] += 12.0
        a[1]["used"] -= 12.0
        with self.assertRaises(ValueError):
            conferir.check_profile(a, 94.0, 93.0)

    def test_media_por_alimento_nao_transfere_falta_entre_itens(self):
        raw = [
            dict(code=food, seed=i, d20_60=str(gap + i))
            for food, gap in [("A", 2), ("B", 6)]
            for i in range(30)
        ]
        out = [dict(code="A", n=30, d20_60=16.5), dict(code="B", n=30, d20_60=20.5)]
        conferir.check_average(raw, out, ("code",), ("d20_60",))
        for broken in (out[:1], out[::-1] + out[:1], [dict(out[0], d20_60=17.5), dict(out[1], d20_60=19.5)]):
            with self.assertRaises(ValueError):
                conferir.check_average(raw, broken, ("code",), ("d20_60",))
