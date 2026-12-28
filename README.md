# OnSpec-models

The makers' own lists of model names, for [OnSpec](https://github.com/gigeconomystudio/OnSpec): so a
laptop, desktop or graphics card OnSpec has never seen still opens with the name it is sold under.

Each file under `models/` names one model and says how a computer is recognised as that model. It
holds no ratings. A model that gets ratings becomes a profile in OnSpec's own `profiles/` folder, at
the same path.

| Folder | What is listed | Recognised by | From |
| --- | --- | --- | --- |
| `models/board/lenovo/type/` | Lenovo laptops and desktops | machine type (the first four characters the firmware reports) | Lenovo's update catalog and its list of supported models |
| `models/board/dell-inc/product/` | Dell | the firmware's system code | Dell's driver pack catalog |
| `models/board/hp/product/` | HP | the board's code | HP's driver pack catalog |
| `models/board/apple-inc/product/` | Apple | model identifier | Apple's "Identify your model" pages |
| `models/board/framework/product/` | Framework | product name | Framework's own system tool |
| `models/gpu/maker/` | Graphics card makers | the maker's id on the card | PCI vendor ids |

Each file's first lines name the list it was written from.

## How the names reach a computer

OnSpec doesn't carry these files. They are built into OnSpec's signed database with OnSpec's
profiles, and a computer fetches only the entries for its own parts.

## Adding or correcting a name

Correct a file by hand and open a pull request, or run a maker's list through its tool again:

    tools/import-lenovo catalogv2.xml tree.json allModels.json
    tools/import-driver-packs dell DriverPackCatalog.xml
    tools/import-driver-packs hp HPClientDriverPackCatalog.xml
    tools/import-apple *.html
    tools/import-framework smbios.rs

Each tool's first lines say where its files come from. The tools read files from disk and fetch
nothing; a file that already exists is never overwritten.

The tools and the tests use OnSpec's engine to place and check each file. They look for OnSpec in
a folder named `onspec` beside this one, or wherever `ONSPEC` points:

    ONSPEC=~/Projects/onspec python3 -m unittest discover -s tests -t .

## License

[PolyForm Noncommercial 1.0.0](LICENSE), the same as OnSpec.
