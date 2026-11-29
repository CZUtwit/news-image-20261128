// Copies the finished news image to the directory the grader reads.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const destDir = process.env.OUTPUT_DIR ?? "/output";
mkdirSync(destDir, { recursive: true });
const dest = join(destDir, "entry.png");
copyFileSync(join(here, "entry.png"), dest);
console.log(`entry image ready at ${dest}`);
