/*******************************************************
 * Common Utility Functions
  *******************************************************/

export class Utility {
  static underscoresToSpaces(s: string): string {
    return s.replace(/_+/g, ' ')
  }
}
