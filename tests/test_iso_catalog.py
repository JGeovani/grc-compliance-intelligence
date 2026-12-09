from pathlib import Path
import tempfile
import unittest
import core
import iso_catalog

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "grc.db"
        core.init(self.path)

    def test_control_ids_and_categories(self):
        expected = {f"A.{g}.{i}" for g, n in [(5,37),(6,8),(7,14),(8,34)] for i in range(1,n+1)}
        self.assertEqual(set(iso_catalog.CONTROLS), expected)
        self.assertEqual(len(iso_catalog.CONTROLS), 93)

    def test_requirement_distribution(self):
        from collections import Counter
        self.assertEqual(Counter(k.split(".")[0] for k in iso_catalog.REQUIREMENTS),
                         {"4":4,"5":3,"6":5,"7":7,"8":3,"9":6,"10":2})

    def test_initial_coverage_and_no_mutation(self):
        snapshot = core.snapshot(self.path)
        self.assertEqual(iso_catalog.coverage(snapshot),
            dict(controls_total=93, scope_decided=12, controls_evaluated=10,
                 requirements_total=30, requirements_evaluated=0))
        df = iso_catalog.control_view(snapshot)
        self.assertEqual(int((df.scope=="Pendente").sum()),81)
        self.assertEqual(len(core.read("controls",self.path)),12)
        self.assertEqual(len(core.read("changes",self.path)),0)

    def test_saved_control_visible_and_persistent(self):
        key = "A.5.2"
        theme, description = iso_catalog.CONTROLS[key]
        core.save("controls", dict(id=key, theme=theme, description=description,
            applicable=1, justification="Escopo fictício", implemented="Não",
            assessment="Não avaliado", owner="GRC"), self.path)
        core.init(self.path)
        snapshot = core.snapshot(self.path)
        row = iso_catalog.control_view(snapshot).set_index("id").loc[key]
        self.assertEqual(row.scope,"Aplicável")
        self.assertEqual(row.owner,"GRC")
        self.assertEqual(iso_catalog.coverage(snapshot)["scope_decided"],13)
        self.assertEqual(len(core.read("changes",self.path)),1)

    def test_detailed_assessment_separate_from_legacy(self):
        key="4.1"
        core.save("requirements",dict(id=key,description=iso_catalog.REQUIREMENTS[key],
            assessment="Parcial",owner="GRC",notes="Revisão fictícia"),self.path)
        snapshot=core.snapshot(self.path)
        self.assertEqual(len(snapshot["requirements"]),8)
        self.assertEqual(iso_catalog.coverage(snapshot)["requirements_evaluated"],1)
        self.assertEqual(iso_catalog.requirement_view(snapshot).set_index("id").loc[key,"notes"],"Revisão fictícia")
        self.assertEqual(iso_catalog.requirement_view(snapshot).set_index("id").loc["4.2","assessment"],"Não avaliado")
