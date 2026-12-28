import type { Language } from "../types";

export const editor: Record<Language, { id: string; starter: string }> = {
  Python: { id: "python", starter: "# Read from standard input and print the answer\n" },
  Java: { id: "java", starter: "import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner in = new Scanner(System.in);\n    }\n}\n" },
  "C++": { id: "cpp", starter: "#include <iostream>\nusing namespace std;\n\nint main() {\n    return 0;\n}\n" },
  Rust: { id: "rust", starter: "use std::io::*;\n\nfn main() {\n    let mut input = String::new();\n    stdin().read_to_string(&mut input).unwrap();\n}\n" },
};
