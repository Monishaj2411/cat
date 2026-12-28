import type { Level, Progress } from "../types";

export const levels: Level[] = [
  { id: 1, name: "Beginner", description: "Variables, conditions, loops, arrays and strings.", questionCount: 5 },
  { id: 2, name: "Intermediate", description: "Recursion, searching, sorting, data structures and OOP.", questionCount: 5 },
  { id: 3, name: "Advanced", description: "Dynamic programming, graphs, trees and optimisation.", questionCount: 5 },
];

export const initialProgress: Progress = {
  Python: { 1: 85, 2: 60 },
  Java: { 1: 55 },
  "C++": { 1: 90, 2: 75 },
  Rust: {},
};
