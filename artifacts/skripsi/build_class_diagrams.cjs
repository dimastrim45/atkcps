const fs = require("fs");
const path = require("path");
const sharp = require("sharp");

const outputDir = path.resolve("artifacts/skripsi/class_diagram_revised");
fs.mkdirSync(outputDir, { recursive: true });

const palette = {
  ink: "#14243a",
  headerTop: "#eef4fa",
  headerBottom: "#dce7f2",
  frame: "#b8cce0",
  paper: "#ffffff",
};

function escapeXml(value) {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&apos;");
}

function textLines(lines, x, startY, options = {}) {
  const {
    fontSize = 16,
    lineHeight = 20,
    fontWeight = 400,
    anchor = "start",
  } = options;
  return lines
    .map(
      (line, index) =>
        `<text x="${x}" y="${startY + index * lineHeight}" ` +
        `font-family="Arial, Helvetica, sans-serif" ` +
        `font-size="${fontSize}" font-weight="${fontWeight}" ` +
        `text-anchor="${anchor}" fill="${palette.ink}">` +
        `${escapeXml(line)}</text>`
    )
    .join("\n");
}

function classBox(config) {
  const {
    x,
    y,
    width,
    title,
    attributes = [],
    operations = [],
    headerHeight = 36,
    attributeHeight = 100,
    operationHeight = 30,
    titleSize = 19,
    bodySize = 16,
    lineHeight = 20,
  } = config;

  const height = headerHeight + attributeHeight + operationHeight;
  const attrTop = y + headerHeight;
  const opTop = attrTop + attributeHeight;
  const titleY = y + Math.round(headerHeight * 0.68);
  const attributeTextY = attrTop + bodySize + 7;
  const operationTextY = opTop + bodySize + 7;

  return {
    x,
    y,
    width,
    height,
    top: y,
    bottom: y + height,
    left: x,
    right: x + width,
    centerX: x + width / 2,
    centerY: y + height / 2,
    svg: `
      <g>
        <rect x="${x}" y="${y}" width="${width}" height="${height}"
              rx="2" fill="${palette.paper}" stroke="${palette.ink}"
              stroke-width="1.6"/>
        <rect x="${x}" y="${y}" width="${width}" height="${headerHeight}"
              rx="2" fill="url(#classHeader)"/>
        <path d="M ${x} ${attrTop} L ${x + width} ${attrTop}"
              stroke="${palette.ink}" stroke-width="1.6"/>
        <path d="M ${x} ${opTop} L ${x + width} ${opTop}"
              stroke="${palette.ink}" stroke-width="1.6"/>
        <text x="${x + width / 2}" y="${titleY}"
              font-family="Arial, Helvetica, sans-serif"
              font-size="${titleSize}" font-weight="700"
              text-anchor="middle" fill="${palette.ink}">${escapeXml(title)}</text>
        ${textLines(attributes, x + 12, attributeTextY, {
          fontSize: bodySize,
          lineHeight,
        })}
        ${textLines(operations, x + 12, operationTextY, {
          fontSize: bodySize,
          lineHeight,
        })}
      </g>`,
  };
}

function defs() {
  return `
    <defs>
      <linearGradient id="classHeader" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="${palette.headerTop}"/>
        <stop offset="100%" stop-color="${palette.headerBottom}"/>
      </linearGradient>
      <marker id="openArrow" markerWidth="10" markerHeight="10"
              refX="8" refY="5" orient="auto" markerUnits="strokeWidth">
        <path d="M 0 1 L 8 5 L 0 9" fill="none"
              stroke="${palette.ink}" stroke-width="1.4"/>
      </marker>
      <marker id="inheritArrow" markerWidth="12" markerHeight="12"
              refX="10" refY="6" orient="auto" markerUnits="strokeWidth">
        <path d="M 0 1 L 10 6 L 0 11 Z" fill="#fff"
              stroke="${palette.ink}" stroke-width="1.4"/>
      </marker>
    </defs>`;
}

function connector(pathData, marker = "openArrow") {
  return `<path d="${pathData}" fill="none" stroke="${palette.ink}"
                stroke-width="2" stroke-linecap="square"
                stroke-linejoin="miter" marker-end="url(#${marker})"/>`;
}

function svgDocument(width, height, content, options = {}) {
  const { framed = false, title = "" } = options;
  return `
    <svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"
         viewBox="0 0 ${width} ${height}">
      ${defs()}
      <rect width="${width}" height="${height}" fill="${palette.paper}"/>
      ${
        framed
          ? `<rect x="7" y="7" width="${width - 14}" height="${height - 14}"
                   rx="9" fill="none" stroke="${palette.frame}" stroke-width="1.5"/>`
          : ""
      }
      ${
        title
          ? `<text x="25" y="36" font-family="Arial, Helvetica, sans-serif"
                   font-size="20" font-weight="700" fill="${palette.ink}">${escapeXml(
                     title
                   )}</text>`
          : ""
      }
      ${content}
    </svg>`;
}

async function buildMasterAndAccess() {
  const width = 1429;
  const height = 925;

  const plant = classBox({
    x: 550,
    y: 20,
    width: 330,
    title: "Plant",
    attributes: [
      "+ id: bigint",
      "+ code: string",
      "+ name: string",
      "+ city: string",
      "+ province: string",
      "+ address: string",
      "+ status: string",
    ],
    operations: [],
    headerHeight: 38,
    attributeHeight: 162,
    operationHeight: 26,
    titleSize: 20,
    bodySize: 17,
    lineHeight: 21,
  });

  const user = classBox({
    x: 550,
    y: 270,
    width: 330,
    title: "User",
    attributes: [
      "+ id: bigint",
      "+ license: string",
      "+ department: string",
      "+ plant_id: bigint",
      "+ password: string",
      "+ email: string (unique)",
      "+ name: string",
    ],
    operations: ["+ login()", "+ logout()"],
    headerHeight: 38,
    attributeHeight: 162,
    operationHeight: 67,
    titleSize: 20,
    bodySize: 17,
    lineHeight: 21,
  });

  const administrator = classBox({
    x: 8,
    y: 570,
    width: 342,
    title: "Administrator",
    attributes: [],
    operations: [
      "+ updateUser()",
      "+ editPlant()",
      "+ tambahPlant()",
      "+ tambahItem()",
      "+ importItem()",
      "+ tambahItemGroup()",
      "+ editItemGroup()",
      "+ tambahBarangMasuk()",
      "+ approveBarangMasuk()",
      "+ cancelBarangMasuk()",
      "+ lihatPermintaan()",
      "+ reopenPermintaan()",
      "+ tambahPengeluaranBarang()",
      "+ tambahSelisihStock()",
      "+ approveSelisihStock()",
      "+ rejectSelisihStock()",
      "+ lihatFeedback()",
      "+ updateFeedback()",
      "+ lihatReports()",
    ],
    headerHeight: 38,
    attributeHeight: 19,
    operationHeight: 296,
    titleSize: 20,
    bodySize: 15,
    lineHeight: 15,
  });

  const manager = classBox({
    x: 365,
    y: 570,
    width: 342,
    title: "Manager",
    attributes: [],
    operations: [
      "+ tambahItem()",
      "+ importItem()",
      "+ tambahItemGroup()",
      "+ editItemGroup()",
      "+ tambahBarangMasuk()",
      "+ approveBarangMasuk()",
      "+ cancelBarangMasuk()",
      "+ lihatPermintaan()",
      "+ reopenPermintaan()",
      "+ tambahPengeluaranBarang()",
      "+ tambahSelisihStock()",
      "+ approveSelisihStock()",
      "+ rejectSelisihStock()",
      "+ lihatFeedback()",
      "+ updateFeedback()",
      "+ lihatReports()",
    ],
    headerHeight: 38,
    attributeHeight: 19,
    operationHeight: 258,
    titleSize: 20,
    bodySize: 15,
    lineHeight: 15,
  });

  const hrAdmin = classBox({
    x: 722,
    y: 570,
    width: 342,
    title: "HR Admin",
    attributes: [],
    operations: [
      "+ tambahItem()",
      "+ importItem()",
      "+ tambahBarangMasuk()",
      "+ lihatPermintaan()",
      "+ tambahPengeluaranBarang()",
      "+ tambahSelisihStock()",
      "+ lihatFeedback()",
      "+ updateFeedback()",
      "+ lihatReports()",
    ],
    headerHeight: 38,
    attributeHeight: 19,
    operationHeight: 170,
    titleSize: 20,
    bodySize: 16,
    lineHeight: 18,
  });

  const staff = classBox({
    x: 1079,
    y: 570,
    width: 342,
    title: "Staff",
    attributes: [],
    operations: [
      "+ lihatItem()",
      "+ lihatPermintaan()",
      "+ buatPermintaan()",
      "+ lihatPengeluaranBarang()",
      "+ lihatFeedback()",
      "+ buatFeedback()",
      "+ updateFeedback()",
      "+ lihatReports()",
    ],
    headerHeight: 38,
    attributeHeight: 19,
    operationHeight: 155,
    titleSize: 20,
    bodySize: 16,
    lineHeight: 18,
  });

  const relationships = [
    connector(`M 715 270 L 715 ${plant.bottom}`),
    connector(
      `M ${administrator.centerX} ${administrator.top} L ${administrator.centerX} 550 L 590 550 L 590 ${user.bottom}`,
      "inheritArrow"
    ),
    connector(
      `M ${manager.centerX} ${manager.top} L ${manager.centerX} 550 L 650 550 L 650 ${user.bottom}`,
      "inheritArrow"
    ),
    connector(
      `M ${hrAdmin.centerX} ${hrAdmin.top} L ${hrAdmin.centerX} 550 L 780 550 L 780 ${user.bottom}`,
      "inheritArrow"
    ),
    connector(
      `M ${staff.centerX} ${staff.top} L ${staff.centerX} 550 L 840 550 L 840 ${user.bottom}`,
      "inheritArrow"
    ),
  ].join("\n");

  const content =
    relationships +
    [
      plant,
      user,
      administrator,
      manager,
      hrAdmin,
      staff,
    ]
      .map((box) => box.svg)
      .join("\n");

  const outputPath = path.join(outputDir, "class_diagram_1_revised.png");
  await sharp(Buffer.from(svgDocument(width, height, content)))
    .png({ compressionLevel: 9, adaptiveFiltering: true })
    .toFile(outputPath);
  return outputPath;
}

async function buildInventoryTransactions() {
  const width = 1015;
  const height = 942;

  const itemGroup = classBox({
    x: 18,
    y: 52,
    width: 265,
    title: "ItemGroup",
    attributes: [
      "+ id: bigint",
      "+ name: string",
      "+ code: string",
      "+ isENG: boolean",
      "+ isFAT: boolean",
      "+ isGFG: boolean",
      "+ isORT: boolean",
      "+ isMIN: boolean",
      "+ isHRAG: boolean",
      "+ isDGSL: boolean",
      "+ isSLS: boolean",
      "+ isMRRT: boolean",
      "+ isDEL: boolean",
      "+ isPROD: boolean",
      "+ isPPC: boolean",
      "+ isRPT: boolean",
      "+ isPRCH: boolean",
    ],
    operations: [],
    headerHeight: 32,
    attributeHeight: 248,
    operationHeight: 22,
    titleSize: 17,
    bodySize: 12,
    lineHeight: 14,
  });

  const item = classBox({
    x: 375,
    y: 52,
    width: 265,
    title: "Item",
    attributes: [
      "+ id: bigint",
      "+ itemgroup_id: bigint",
      "+ name: string",
      "+ uom: string",
      "+ price: decimal(10,2)",
      "+ qty: integer",
      "+ min_qty: integer",
      "+ status: string",
    ],
    operations: [],
    headerHeight: 32,
    attributeHeight: 130,
    operationHeight: 22,
    titleSize: 17,
    bodySize: 13,
    lineHeight: 15,
  });

  const movingAverage = classBox({
    x: 732,
    y: 52,
    width: 265,
    title: "MovingAverage",
    attributes: [
      "+ id: bigint",
      "+ itemIn_id: bigint",
      "+ qtyIn: integer",
      "+ totalIn: decimal(15,2)",
      "+ DocTypeIn: string",
      "+ DocNumIn: string",
      "+ itemOut_id: bigint",
      "+ qtyOut: integer",
      "+ totalOut: decimal(15,2)",
      "+ DocTypeOut: string",
      "+ DocNumOut: string",
      "+ itemSaldo_id: bigint",
      "+ qtySaldo: integer",
      "+ totalSaldo: decimal(15,2)",
      "+ docdate: date",
    ],
    operations: [],
    headerHeight: 32,
    attributeHeight: 224,
    operationHeight: 22,
    titleSize: 17,
    bodySize: 12,
    lineHeight: 14,
  });

  const barangMasuk = classBox({
    x: 18,
    y: 380,
    width: 290,
    title: "BarangMasuk",
    attributes: [
      "+ id: bigint",
      "+ DocId: integer",
      "+ docnum: string",
      "+ docdate: date",
      "+ expdate: date",
      "+ qty: integer",
      "+ price: decimal(10,2)",
      "+ subtotal: decimal(15,2)",
      "+ admin: string",
      "+ po_docnum: string",
      "+ remarks: string",
      "+ status: string",
    ],
    operations: [],
    headerHeight: 32,
    attributeHeight: 190,
    operationHeight: 22,
    titleSize: 17,
    bodySize: 13,
    lineHeight: 15,
  });

  const permintaan = classBox({
    x: 362,
    y: 310,
    width: 290,
    title: "Permintaan",
    attributes: [
      "+ id: bigint",
      "+ DocId: integer",
      "+ user_id: bigint",
      "+ requester: string",
      "+ item_id: bigint",
      "+ qty: integer",
      "+ opinion: string",
      "+ price: decimal(10,2)",
      "+ expdate: date",
      "+ docnum: string",
      "+ docdate: date",
      "+ dueDate: date",
      "+ status: string",
      "+ remarks: string",
    ],
    operations: [],
    headerHeight: 32,
    attributeHeight: 220,
    operationHeight: 22,
    titleSize: 17,
    bodySize: 13,
    lineHeight: 15,
  });

  const selisih = classBox({
    x: 705,
    y: 380,
    width: 292,
    title: "Selisih",
    attributes: [
      "+ id: bigint",
      "+ DocId: integer",
      "+ item_id: bigint",
      "+ docnum: string",
      "+ docdate: date",
      "+ qty: integer",
      "+ admin: string",
      "+ remarks: string",
      "+ status: string",
    ],
    operations: [],
    headerHeight: 32,
    attributeHeight: 150,
    operationHeight: 22,
    titleSize: 17,
    bodySize: 13,
    lineHeight: 15,
  });

  const user = classBox({
    x: 18,
    y: 690,
    width: 290,
    title: "User",
    attributes: [
      "+ id: bigint",
      "+ license: string",
      "+ department: string",
      "+ plant_id: bigint",
      "+ password: string",
      "+ email: string (unique)",
      "+ name: string",
    ],
    operations: [],
    headerHeight: 32,
    attributeHeight: 120,
    operationHeight: 22,
    titleSize: 17,
    bodySize: 13,
    lineHeight: 15,
  });

  const pengeluaran = classBox({
    x: 362,
    y: 640,
    width: 335,
    title: "Pengeluaran",
    attributes: [
      "+ id: bigint",
      "+ DocId: integer",
      "+ permintaan_id: bigint",
      "+ user_id: bigint",
      "+ requester_name: string",
      "+ admin: string",
      "+ item_id: bigint",
      "+ qty: integer",
      "+ price: decimal(10,2)",
      "+ subtotal: decimal(15,2)",
      "+ expdate: date",
      "+ docnum: string",
      "+ docdate: date",
      "+ status: string",
      "+ remarks: string",
    ],
    operations: [],
    headerHeight: 32,
    attributeHeight: 232,
    operationHeight: 22,
    titleSize: 17,
    bodySize: 13,
    lineHeight: 15,
  });

  const relationships = [
    connector(`M ${movingAverage.left} 145 L ${item.right} 145`),
    connector(`M ${item.left} 145 L ${itemGroup.right} 145`),
    connector(
      `M ${barangMasuk.right} 400 L 335 400 L 335 265 L 430 265 L 430 ${item.bottom}`
    ),
    connector(
      `M ${permintaan.centerX} ${permintaan.top} L ${permintaan.centerX} ${item.bottom}`
    ),
    connector(
      `M ${selisih.left} 400 L 675 400 L 675 265 L 585 265 L 585 ${item.bottom}`
    ),
    connector(
      `M ${pengeluaran.centerX} ${pengeluaran.top} L ${permintaan.centerX} ${permintaan.bottom}`
    ),
    connector(
      `M ${barangMasuk.centerX} ${barangMasuk.bottom} L ${barangMasuk.centerX} ${user.top}`
    ),
    connector(
      `M ${permintaan.left} 490 L 330 490 L 330 655 L 280 655 L 280 ${user.top}`
    ),
    connector(
      `M ${user.right} 720 L 345 720 L 345 610 L 508 610 C 508 596 528 596 528 610 L 675 610 L 675 570 L ${selisih.left} 570`
    ),
    connector(
      `M ${pengeluaran.left} 790 L ${user.right} 790`
    ),
  ].join("\n");

  const content =
    relationships +
    [
      itemGroup,
      item,
      movingAverage,
      barangMasuk,
      permintaan,
      selisih,
      user,
      pengeluaran,
    ]
      .map((box) => box.svg)
      .join("\n");

  const outputPath = path.join(outputDir, "class_diagram_2_revised.png");
  await sharp(
    Buffer.from(
      svgDocument(width, height, content, {
        framed: true,
        title: "Transaksi Inventori",
      })
    )
  )
    .png({ compressionLevel: 9, adaptiveFiltering: true })
    .toFile(outputPath);
  return outputPath;
}

async function buildFeedbackAndChat() {
  const width = 445;
  const height = 942;

  const user = classBox({
    x: 55,
    y: 60,
    width: 335,
    title: "User",
    attributes: ["+ id: bigint", "+ name: string", "+ department: string"],
    operations: [],
    headerHeight: 36,
    attributeHeight: 80,
    operationHeight: 27,
    titleSize: 20,
    bodySize: 16,
    lineHeight: 21,
  });

  const feedback = classBox({
    x: 45,
    y: 300,
    width: 355,
    title: "Feedback",
    attributes: [
      "+ id: bigint",
      "+ user_id: bigint",
      "+ admin_id: bigint",
      "+ DocId: integer",
      "+ feedback_docnum: string",
      "+ docdate: date",
      "+ topic: string",
      "+ status: string",
      "+ is_read: boolean",
    ],
    operations: [],
    headerHeight: 36,
    attributeHeight: 205,
    operationHeight: 27,
    titleSize: 20,
    bodySize: 16,
    lineHeight: 21,
  });

  const chat = classBox({
    x: 30,
    y: 660,
    width: 385,
    title: "Chat",
    attributes: [
      "+ id: bigint",
      "+ feedback_id: bigint",
      "+ user_id: bigint",
      "+ staff_id: bigint",
      "+ message: text",
      "+ message_type: enum('text', 'image')",
      "+ image_path: string",
      "+ is_read: boolean",
    ],
    operations: [],
    headerHeight: 36,
    attributeHeight: 185,
    operationHeight: 27,
    titleSize: 20,
    bodySize: 16,
    lineHeight: 21,
  });

  const relationships = [
    connector(
      `M ${feedback.centerX} ${feedback.top} L ${feedback.centerX} ${user.bottom}`
    ),
    connector(
      `M ${chat.centerX} ${chat.top} L ${chat.centerX} ${feedback.bottom}`
    ),
    connector(
      `M ${chat.right} 780 L 430 780 L 430 130 L ${user.right} 130`
    ),
  ].join("\n");

  const content =
    relationships + [user, feedback, chat].map((box) => box.svg).join("\n");
  const outputPath = path.join(outputDir, "class_diagram_3_revised.png");
  await sharp(
    Buffer.from(
      svgDocument(width, height, content, {
        framed: true,
        title: "Feedback dan Chat",
      })
    )
  )
    .png({ compressionLevel: 9, adaptiveFiltering: true })
    .toFile(outputPath);
  return outputPath;
}

async function main() {
  const outputs = [
    await buildMasterAndAccess(),
    await buildInventoryTransactions(),
    await buildFeedbackAndChat(),
  ];
  const expected = new Map([
    ["class_diagram_1_revised.png", [1429, 925]],
    ["class_diagram_2_revised.png", [1015, 942]],
    ["class_diagram_3_revised.png", [445, 942]],
  ]);
  for (const outputPath of outputs) {
    const metadata = await sharp(outputPath).metadata();
    const [width, height] = expected.get(path.basename(outputPath));
    if (metadata.width !== width || metadata.height !== height) {
      throw new Error(
        `${outputPath}: expected ${width}x${height}, ` +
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
