# CMM Connect with Line XBlock

![coverage](coverage-badge.svg)

[Leer en Español](README_ES.md)

CMM Connect with Line XBlock is an educational tool designed to integrate into [edX courses](https://www.edx.org/). It lets students do the classic matching activity: connect related items between two columns by drawing a line between them, which is useful for assessing their understanding of relationships, definitions, causes/effects, or any pair of related concepts.

Right now this XBlock is only available in Spanish.

![CMM Connect with Line XBlock Usage Example](connectwithline/static/images/example.png)

## Installation

The installation method for CMM Connect with Line XBlock may vary depending on your Open edX setup. You are encouraged to consult the [official documentation](https://edx.readthedocs.io/projects/edx-installing-configuring-and-running/en/latest/configuration/install_xblock.html) for detailed guidance.

To activate CMM Connect with Line XBlock in a course, it needs to be added to the list of advanced modules. This can be done in the course's advanced settings by entering `connectwithline` as the module name.

## How to Use

- Create the items for the left and right columns in Studio (each column can have a different number of items, and content accepts HTML)
- Set up one or more valid correct combinations by mapping each left item to the right item it should connect to
- Students click one item on each side to draw a connecting line; clicking a connected item again lets them redo it
- Students submit their answer to get it graded, and can retry until they run out of attempts (if a limit is set)

### Content Configuration

The CMM Connect with Line XBlock allows you to configure:

- **Display Name**: The module's title shown to students
- **Left/Right column title**: Text shown above each column (accepts HTML)
- **Left/Right column items**: The items to connect on each side (accepts HTML, independent count per column)
- **Correct connections**: One or more valid left-to-right mappings; the student only needs to match one of them
- **Colors**: Separate colors for an active connection, a correct connection, an incorrect connection, and the revealed-answer overlay
- **Weight**: The problem's weight for grading
- **Number of attempts**: How many times a student can submit an answer (0 for unlimited)
- **Show answer**: Whether students can reveal a correct combination once their attempts run out

![XBlock Configuration](connectwithline/static/images/example-studio.png)

## Use Cases

- Matching terms with their definitions
- Connecting causes with their effects
- Pairing countries with their capitals
- Associating formulas with their names or use cases
- Any two-column relationship exercise

## Scoring

The CMM Connect with Line XBlock assigns scores based on:
- Full credit when the student's connections match any one of the configured correct combinations exactly
- No credit otherwise, with per-connection feedback (correct/incorrect) shown after each attempt

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

## Support

To report issues or request new features, please create an issue in the project repository.
