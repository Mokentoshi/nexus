import js from "@eslint/js"
import ts from "typescript-eslint"
export default [
 {files:["app/**/*.ts","app/**/*.tsx"],...js.configs.recommended},
 ...ts.configs.recommended
]
