import importlib.util, tempfile, unittest, os
spec=importlib.util.spec_from_file_location("playlist_app","app/v2/app.py")
app=importlib.util.module_from_spec(spec); spec.loader.exec_module(app)
class AppTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); app.DB_PATH=os.path.join(self.tmp.name,"db.sqlite"); app.migrate()
 def tearDown(self): self.tmp.cleanup()
 def test_migration_additive_columns(self):
  with app.connect() as db:
   cols={r["name"] for r in db.execute("PRAGMA table_info(items)")}
  self.assertTrue({"dur","duration_s","language"} <= cols)
 def test_old_duration_conversion(self): self.assertEqual(app.seconds("12:30"),750)
 def test_duration_display(self):
  with app.connect() as db:
   db.execute("INSERT INTO items(title,dur,duration_s,language) VALUES(?,?,?,?)",("x","12:30",750,"en"))
   row=db.execute("SELECT * FROM items").fetchone()
  self.assertEqual(app.show(row)["dur"],"12:30")
 def test_wal_enabled(self):
  with app.connect() as db: self.assertEqual(db.execute("PRAGMA journal_mode").fetchone()[0].lower(),"wal")
if __name__=="__main__": unittest.main()
