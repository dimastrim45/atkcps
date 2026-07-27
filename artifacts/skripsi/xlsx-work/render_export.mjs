import fs from "node:fs/promises";
import { FileBlob, SpreadsheetFile } from "@oai/artifact-tool";

const inputPath =
  "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/exports-revisi/item-report-revisi.xlsx";
const outputPath =
  "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/screenshots-revisi/26-report-export-excel.png";

const input = await FileBlob.load(inputPath);
const workbook = await SpreadsheetFile.importXlsx(input);

const sheetInfo = await workbook.inspect({
  kind: "sheet",
  include: "id,name",
  maxChars: 3000,
});
console.log(sheetInfo.ndjson);

const overview = await workbook.inspect({
  kind: "workbook,sheet,table",
  maxChars: 6000,
  tableMaxRows: 8,
  tableMaxCols: 12,
  tableMaxCellChars: 80,
});
console.log(overview.ndjson);

const firstSheet = workbook.worksheets.getItemAt(0);
const usedRange = firstSheet.getUsedRange(true);
const keyRange = await workbook.inspect({
  kind: "table",
  sheetId: firstSheet.name,
  range: usedRange.address,
  include: "values,formulas",
  tableMaxRows: 15,
  tableMaxCols: 12,
  maxChars: 9000,
});
console.log(keyRange.ndjson);

const formulaErrors = await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 300 },
  summary: "final formula error scan",
  maxChars: 3000,
});
console.log(formulaErrors.ndjson);

const preview = await workbook.render({
  sheetName: firstSheet.name,
  range: usedRange.address,
  scale: 1.4,
  format: "png",
});
await fs.writeFile(outputPath, new Uint8Array(await preview.arrayBuffer()));
console.log(`rendered=${outputPath}`);
