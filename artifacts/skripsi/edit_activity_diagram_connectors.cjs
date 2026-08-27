// Deterministic connector overlays for the thesis activity diagrams.
const fs = require("fs");
const path = require("path");
const sharp = require("sharp");

const sourceDir = path.resolve(
  "artifacts/skripsi/activity_source_images"
);
const outputDir = path.resolve(
  "artifacts/skripsi/activity_edited_images"
);

fs.mkdirSync(outputDir, { recursive: true });

const edits = [
  {
    input: "image19.jpg",
    output: "image19_connectors.png",
    width: 662,
    height: 1011,
    svg: `
      <svg width="662" height="1011" xmlns="http://www.w3.org/2000/svg">
        <!-- Bottom success message joins the existing return path. -->
        <path d="M 612 712 L 630 712"
              fill="none" stroke="#000" stroke-width="1.2"
              stroke-linecap="square" stroke-linejoin="miter"/>
        <polygon points="630,712 624,708 624,716" fill="#000"/>

        <!-- Bottom failure message returns directly to plant data. -->
        <path d="M 390 842 L 390 849"
              fill="none" stroke="#000" stroke-width="1.2"
              stroke-linecap="square"/>
        <polygon points="390,850 386,844 394,844" fill="#000"/>
      </svg>`,
  },
  {
    input: "image21.jpg",
    output: "image21_connectors.png",
    width: 661,
    height: 801,
    svg: `
      <svg width="661" height="801" xmlns="http://www.w3.org/2000/svg">
        <path d="M 608 510 L 608 660 L 540 660"
              fill="none" stroke="#000" stroke-width="1.2"
              stroke-linecap="square" stroke-linejoin="miter"/>
        <polygon points="540,660 546,656 546,664" fill="#000"/>
      </svg>`,
  },
  {
    input: "image22.jpg",
    output: "image22_connectors.png",
    width: 661,
    height: 1061,
    svg: `
      <svg width="661" height="1061" xmlns="http://www.w3.org/2000/svg">
        <!-- Bottom success message joins the existing return path. -->
        <path d="M 611 721 L 620 721"
              fill="none" stroke="#000" stroke-width="1.2"
              stroke-linecap="square" stroke-linejoin="miter"/>
        <polygon points="620,721 614,717 614,725" fill="#000"/>
      </svg>`,
  },
  {
    input: "image25.jpg",
    output: "image25_connectors.png",
    width: 662,
    height: 802,
    svg: `
      <svg width="662" height="802" xmlns="http://www.w3.org/2000/svg">
        <!-- Cancel returns around the annotation area to the data list. -->
        <path d="M 100 371 L 100 510 L 23 510 L 23 670 L 335 670"
              fill="none" stroke="#000" stroke-width="1.2"
              stroke-linecap="square" stroke-linejoin="miter"/>
        <polygon points="335,670 329,666 329,674" fill="#000"/>
      </svg>`,
  },
];

async function main() {
  for (const edit of edits) {
    const inputPath = path.join(sourceDir, edit.input);
    const outputPath = path.join(outputDir, edit.output);
    await sharp(inputPath)
      .composite([{ input: Buffer.from(edit.svg), top: 0, left: 0 }])
      .png({ compressionLevel: 9, adaptiveFiltering: true })
      .toFile(outputPath);

    const metadata = await sharp(outputPath).metadata();
    if (metadata.width !== edit.width || metadata.height !== edit.height) {
      throw new Error(
        `${edit.output}: expected ${edit.width}x${edit.height}, ` +
          `received ${metadata.width}x${metadata.height}`
      );
    }
    console.log(outputPath);
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
