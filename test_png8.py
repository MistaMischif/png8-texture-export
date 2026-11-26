import tempfile
import unittest
from pathlib import Path
from PIL import Image
from png8 import convert, chunks, batch

class ConversionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_all_alpha_levels_and_metadata(self):
        source = self.root / 'source.png'
        image = Image.new('RGBA', (256, 1))
        image.putdata([(27, 81, 143, a) for a in range(256)])
        image.save(source, icc_profile=b'test-profile')
        before = source.read_bytes()
        result = convert(source, self.root / 'out.png')
        self.assertTrue(result['rgba_exact'])
        self.assertEqual(before, source.read_bytes())
        self.assertEqual(set(result['chunks']), {'IHDR','PLTE','tRNS','IDAT','IEND'})

    def test_quantization_retains_alpha(self):
        source = self.root / 'source.png'
        image = Image.new('RGBA', (32, 32))
        image.putdata([(x*8,y*8,(x+y)*4,128 if x%2 else 255) for y in range(32) for x in range(32)])
        image.save(source)
        result = convert(source, self.root / 'out.png')
        self.assertTrue(result['alpha_exact'])
        self.assertFalse(result['rgba_exact'])
        with Image.open(self.root / 'out.png') as saved:
            self.assertEqual(image.getchannel('A').tobytes(),saved.convert('RGBA').getchannel('A').tobytes())

    def test_no_overwrite(self):
        source = self.root / 'source.png'
        Image.new('RGBA', (1,1),(1,2,3,4)).save(source)
        with self.assertRaises(ValueError):
            convert(source, source)
        output = self.root / 'out.png'
        output.write_bytes(b'keep me')
        with self.assertRaises(FileExistsError):
            convert(source, output)
        self.assertEqual(output.read_bytes(), b'keep me')

    def test_duplicates_and_corruption(self):
        a, b = self.root / 'a', self.root / 'b'
        a.mkdir(); b.mkdir()
        for folder in (a,b):
            Image.new('RGBA',(1,1)).save(folder / 'same.png')
        bad = self.root / 'bad.png'
        bad.write_bytes(b'not an image')
        results, report = batch([a/'same.png', b/'same.png', bad], self.root/'output')
        self.assertEqual([r['status'] for r in results], ['failed']*3)
        self.assertTrue(Path(report).exists())
        self.assertEqual(list((self.root/'output').glob('*.png')), [])

    def test_reject_animation(self):
        source = self.root/'animated.png'
        Image.new('RGBA',(2,2),'red').save(source,save_all=True,append_images=[Image.new('RGBA',(2,2),'blue')])
        with self.assertRaisesRegex(ValueError,'Animated'):
            convert(source,self.root/'out.png')

    def test_quantization_does_not_block_export(self):
        source = self.root/'complex.png'
        image = Image.new('RGBA',(32,32))
        image.putdata([(x*8,y*8,(x+y)*4,255) for y in range(32) for x in range(32)])
        image.save(source)
        result = convert(source,self.root/'out.png')
        self.assertGreater(result['color_error'], 0)
        self.assertTrue((self.root/'out.png').exists())

    def test_overwrite_without_backups_or_duplicates(self):
        source = self.root / 'original.PNG'
        Image.new('RGBA', (8, 8), (30, 60, 90, 123)).save(source, icc_profile=b'test')
        original = source.read_bytes()
        result = convert(source, source, overwrite_original=True)
        self.assertNotIn('backup', result)
        self.assertNotEqual(source.read_bytes(), original)
        self.assertTrue(result['alpha_exact'])
        second = convert(source, source, overwrite_original=True)
        self.assertTrue(second['overwritten'])
        self.assertEqual(list(self.root.iterdir()), [source])

    def test_failed_overwrite_preserves_original(self):
        source = self.root / 'bad.png'
        source.write_bytes(b'unchanged')
        results, _ = batch([source], overwrite_original=True)
        self.assertEqual(results[0]['status'], 'failed')
        self.assertEqual(source.read_bytes(), b'unchanged')
        self.assertFalse((self.root/'.png8-backups').exists())

    def test_overwrite_same_names_in_different_folders(self):
        files = []
        for name in ('a', 'b'):
            folder = self.root/name
            folder.mkdir()
            path = folder/'same.png'
            Image.new('RGBA', (1,1), (5,10,15,20)).save(path)
            files.append(path)
        results, _ = batch(files, overwrite_original=True)
        self.assertEqual([r['status'] for r in results], ['converted', 'converted'])
        for source in files:
            self.assertEqual(list(source.parent.glob('*.png')), [source])
            self.assertFalse((source.parent/'.png8-backups').exists())

if __name__ == '__main__':
    unittest.main()
