Generator
⚡ The One-Pointer (TL;DR)
A generator produces values lazily, one at a time, using yield, preserving its execution state between iterations, which makes it highly memory-efficient for large or infinite data streams.
📖 Deep Dive (Core Concepts)
What Is a Generator?

A generator is a special type of iterator in Python that produces values on demand instead of creating and storing all values in memory at once.

Generators are typically created in two ways:

Generator functions using yield
Generator expressions using (...)

The key idea is lazy evaluation:

Don't calculate everything now. Calculate the next value only when someone asks for it.

This makes generators particularly useful for:

Large datasets
File processing
Data pipelines
Streaming APIs
Log processing
ETL pipelines
Infinite sequences
Memory-sensitive applications