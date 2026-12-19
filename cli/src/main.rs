//! Runs many cases in one process, for tests/differential.py.
//!
//! A case is a pattern and a text, each with its length before it. Numbers have four bytes, lowest first. An answer is
//! one byte: 0 if the pattern is refused, and otherwise 1, and 2 more if it stands for the whole text, and 4 more if
//! it stands for some part. Then that part's start and end follow.

use std::io::{self, Read, Write};

use coilregex::Regex;

fn number(input: &[u8], at: &mut usize) -> usize {
    let bytes = [input[*at], input[*at + 1], input[*at + 2], input[*at + 3]];
    *at += 4;
    u32::from_le_bytes(bytes) as usize
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();

    let mut output: Vec<u8> = Vec::new();
    let mut at = 0;
    while at < input.len() {
        let length = number(&input, &mut at);
        let pattern = &input[at..at + length];
        at += length;
        let length = number(&input, &mut at);
        let text = &input[at..at + length];
        at += length;
        match Regex::new(pattern) {
            Some(regex) => {
                let whole = if regex.matches(text) { 2 } else { 0 };
                match regex.find(text) {
                    Some((start, end)) => {
                        output.push(5 + whole);
                        output.extend_from_slice(&(start as u32).to_le_bytes());
                        output.extend_from_slice(&(end as u32).to_le_bytes());
                    }
                    None => output.push(1 + whole),
                }
            }
            None => output.push(0),
        }
    }
    io::stdout().write_all(&output).unwrap();
}
