// Refined connector geometry for Gambar 3.5 and Gambar 3.8.
const fs = require("fs");
const path = require("path");
const sharp = require("sharp");

const sourceDir = path.resolve(
  "artifacts/skripsi/activity_source_images"
);
const outputDir = path.resolve(
  "artifacts/skripsi/activity_edited_images_v2"
);

fs.mkdirSync(outputDir, { recursive: true });

async function editPlantDiagram() {
  const inputPath = path.join(sourceDir, "image19.jpg");
  const outputPath = path.join(outputDir, "image19_connectors_v2.png");

  // Preserve the original process box exactly, then reposition it downward.
  const plantBox = await sharp(inputPath)
    .extract({ left: 342, top: 850, width: 97, height: 41 })
    .png()
    .toBuffer();

  const cleanupLayer = Buffer.from(`
    <svg width="662" height="1011" xmlns="http://www.w3.org/2000/svg">
      <!-- Remove the old plant box, its old incoming rail, and terminal line. -->
      <rect x="335" y="843" width="126" height="59" fill="#fff"/>
      <rect x="451" y="864" width="181" height="14" fill="#fff"/>
      <rect x="384" y="890" width="13" height="35" fill="#fff"/>
    </svg>
  `);

  const connectorLayer = Buffer.from(`
    <svg width="662" height="1011" xmlns="http://www.w3.org/2000/svg">
      <!-- Success message joins the return route without an arrow at the join. -->
      <path d="M 612 712 L 630 712"
            fill="none" stroke="#000" stroke-width="1.2"
            stroke-linecap="square" stroke-linejoin="miter"/>

      <!-- The route ends with its arrow pointing into the plant-data process. -->
      <path d="M 630 863 L 630 886 L 438 886"
            fill="none" stroke="#000" stroke-width="1.2"
            stroke-linecap="square" stroke-linejoin="miter"/>
      <polygon points="438,886 444,882 444,890" fill="#000"/>

      <!-- Failure message now has a visible connector into the lowered process. -->
      <path d="M 390 842 L 390 865"
            fill="none" stroke="#000" stroke-width="1.2"
            stroke-linecap="square"/>
      <polygon points="390,866 386,860 394,860" fill="#000"/>

      <!-- Reconnect the lowered process to the final state. -->
      <path d="M 390 906 L 390 924"
            fill="none" stroke="#000" stroke-width="1.2"
            stroke-linecap="square"/>
      <polygon points="390,925 386,919 394,919" fill="#000"/>
    </svg>
  `);

  await sharp(inputPath)
    .composite([
      { input: cleanupLayer, top: 0, left: 0 },
      { input: plantBox, top: 866, left: 342 },
      { input: connectorLayer, top: 0, left: 0 },
    ])
    .png({ compressionLevel: 9, adaptiveFiltering: true })
    .toFile(outputPath);

  return outputPath;
}

async function editItemGroupDiagram() {
  const inputPath = path.join(sourceDir, "image22.jpg");
  const outputPath = path.join(outputDir, "image22_connectors_v2.png");
  const connectorLayer = Buffer.from(`
    <svg width="661" height="1061" xmlns="http://www.w3.org/2000/svg">
      <!-- Join the existing return route without pointing an arrow at the line. -->
      <path d="M 611 721 L 620 721"
            fill="none" stroke="#000" stroke-width="1.2"
            stroke-linecap="square" stroke-linejoin="miter"/>
    </svg>
  `);

  await sharp(inputPath)
    .composite([{ input: connectorLayer, top: 0, left: 0 }])
    .png({ compressionLevel: 9, adaptiveFiltering: true })
    .toFile(outputPath);

  return outputPath;
}

async function main() {
  const outputs = [
    await editPlantDiagram(),
    await editItemGroupDiagram(),
  ];

  const expected = new Map([
    ["image19_connectors_v2.png", [662, 1011]],
    ["image22_connectors_v2.png", [661, 1061]],
  ]);

  for (const outputPath of outputs) {
    const metadata = await sharp(outputPath).metadata();
    const [expectedWidth, expectedHeight] = expected.get(
      path.basename(outputPath)
    );
    if (
      metadata.width !== expectedWidth ||
      metadata.height !== expectedHeight
    ) {
      throw new Error(
        `${outputPath}: expected ${expectedWidth}x${expectedHeight}, ` +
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
