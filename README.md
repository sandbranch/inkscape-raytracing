> **sandbranch `inkscape-1.4` branch.** Tested with Inkscape 1.4.3 (Python
> 3.14, inkex 1.4) in mm, px and scaled documents, by measuring the traced
> beams: reflection angles are exact, splitters split at the right angles,
> and generated lenses focus at their focal length. This branch fixes:
>
> - No beams at all in a document without a `viewBox` (the page border was
>   taken from an empty viewBox), and a wrong border for a viewBox that does
>   not start at 0,0.
> - Beams drawn shifted when the layer has a transform (common after a page
>   resize): the rays were computed in page coordinates and written into the
>   transformed layer.
> - Clones of beams failed with "not inside a layer" and lost their style.
> - `Lens...` biconvex/biconcave lenses used the edge thickness where the
>   thick lens equation needs the centre thickness: f = 50 mm came out as
>   50.33 mm. Plano lenses were already exact.
> - `Set material as` options now have untranslated values, so the material
>   no longer depends on the interface language (upstream issue #13).
> - The lens outline is 0.5 pt on paper; a bare `0.5pt` in CSS is 0.5 pt
>   of user units, 0.67 mm in a mm document (spotted in Mario Voigt's
>   MightyScape copy, which used 1 px).
> - `lens.inx` in the Inkscape 1.x format (`optiongroup` instead of `enum`,
>   `<option>`, `<name>`), and combo boxes for the option lists, as in
>   MightyScape.
> - A deprecated `Transform *` (inkex 1.4 prints a warning, which Inkscape
>   shows as an error) and the test suite, which imported a bundled inkex that
>   is no longer in the repository.
>
> Tests: `tests/integration/test_inkscape14.py`, run on GitHub Actions for
> Python 3.10 to 3.14. `dev/install.sh` symlinks the extension into Inkscape.

<img  src="https://github.com/damienBloch/inkscape-raytracing/blob/master/pictures/logo.jpeg" height="170" align="right"/>

# Inkscape Ray Optics

An extension for Inkscape that makes it easier to draw optical diagrams. 

Allows to annotate Inkscape primitives with optical properties and draws beam paths by taking into account reflection and refraction. 

[Bug reports](https://github.com/damienBloch/inkscape-raytracing/issues) or [suggestions](https://github.com/damienBloch/inkscape-raytracing/discussions) are welcome.

## Examples


| <img src="./pictures/sphere.svg"  width="600"> |
|:--:|
| *Beams through a sphere* |


| <img src="./pictures/blue_table.png"  width="600"> |
|:--:|
| *Optical table planning* |

## How to install 

- Download the zip folder containing the extension source code (Code > Download ZIP).  
- Extract the content of the ZIP folder in Inkscape user extensions directory.<br />The location of the extensions directory can be found in Inkscape with Edit > Preferences > System > User extensions.
- Restart Inkscape if open.

For Linux users this can typically be done with:
  ```shell
  cd ~/.config/inkscape/extensions
  git clone https://github.com/damienBloch/inkscape-raytracing
  ```
  
## Requirements
 
 * [Inkscape 1.2](https://inkscape.org/release/) or above.<br />The extension was not tested with older versions of Inkscape.
  
In addition, this extension also requires the following programs, but they are usually already installed with Inkscape:
  
   * [Python 3.9](https://www.python.org/downloads/) or above  
   * [NumPy](https://numpy.org/install/)
   * [Inkex](https://pypi.org/project/inkex/) 

If the version of python used by Inkscape doesn't satisfy the requirement, the interpreter can be changed by following these [instructions](https://wiki.inkscape.org/wiki/Extension_Interpreters#Selecting_a_specific_interpreter_version_.28via_preferences_file.29).
  

## How to use 

### 1. For each optical element or group of elements, select it and choose its material with `Extensions > Optics > Set material as...`:

<img src="./pictures/ray_tracing_1.png"  width="800">

The material can be one of the following:

  * `Beam`: source of the ray. Need at least one element with this property to see an effect. Typically the element should be a straight line.
  * `Mirror`: reflects an incoming beam. Element can be a closed or open shape.
  * `Beam dump`: absorbs all incoming beams. Element can be a closed or open shape.
  * `Beam splitter`: for each incoming beam, produces one transmitted beam and one reflected beam. Element can be a closed or open shape, but closed shape will cause the number of beams to increase exponentially.
  * `Glass`: with optical index. Transmits and bends a beam depending on its optical index. **Element must be a closed shape**.

This will automatically write some text in the element description. This text is used to reccord the properties of the elements. It is also possible to directly write the text in the description.
  
An element can have at most one optical property and will be ignored if it has two or more.

It is possible to add complementary text in the description. If it doesn't have the syntax `optics:<something>`, the extra text will simply be ignored.



### 2. Select the elements to render and run the extension with `Extensions > Optics > Ray Tracing`:

<img src="./pictures/ray_tracing_2.png"  width="800">

### 3. This will trace all the beams originated from a beam element:

<img src="./pictures/ray_tracing_3.png"  width="800">

The beams are added to a new sub-layer `generated_beams` of their parent layer.

Note that the borders of the document blocks the beams and all objects outside the document page will be ignored.


## Tips

* Using `Extensions > Optics > Lens...` adds a lens to the document with the right radius of curvature to get the desired focal length.
* For frequent use, it is possible to bind an extension to a hotkey with `Edit > Preferences > Interface > Keyboard Shortcuts > Extensions`. 
* This extension is compatible with clone objects (`Edit > Clone`). They are symbolic clones that mirrors all changes applied to the original object. 


## Known limitations

* Cannot write the properties in a group description. They must be written in the primitives description. 
* Avoid overlapping or touching elements. It won't cause Inkscape to crash, but might give unexpected results.
* The same goes for self-intersecting paths.
* Text elements are ignored whatever their description. If they need to be considered, they must be converted to path first.
