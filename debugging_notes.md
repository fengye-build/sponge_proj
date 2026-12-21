# Debugging Notes

## Issue 001
Problem:
The statistics of the relevant quantity failed

Root Cause:
Use "Between" did not consider the case for blank or messy "str" case

Solution:
Limited proceesing of messy and empty values, and then do filtering.

Lesson:
Ensure the type of column before handing the data

