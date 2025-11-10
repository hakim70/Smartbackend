import 'package:flutter/material.dart';
import 'package:flutter/cupertino.dart'; // Import for Cupertino widgets

class NotificationCard extends StatelessWidget {
  final String detection_date;
  final double confidence;
  final String label;
  final Color? backgroundColor; // Added for customizable background
  final Color? textColor;     // Added for customizable text color

  const NotificationCard({
    super.key,
    required this.detection_date,
    required this.confidence,
    required this.label,
    this.backgroundColor, // Use the provided color or default
    this.textColor,       // Use the provided color or default
  });

  @override
  Widget build(BuildContext context) {
    final Color confidenceColor = confidence > 0.85
        ? CupertinoColors.systemGreen
        : confidence > 0.6
        ? CupertinoColors.systemOrange
        : CupertinoColors.systemRed;

    final String confidencePercentage =
        '${(confidence * 100).toStringAsFixed(0)}%';

    final Color effectiveTextColor = textColor ?? CupertinoColors.black; // Default to black if null
    final Color effectiveBackgroundColor = backgroundColor ?? const Color.fromRGBO(20, 20, 20, 0.03);

    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 16.0, vertical: 8.0),
      decoration: BoxDecoration(
        color: effectiveBackgroundColor,
        borderRadius: BorderRadius.circular(10.0), // More rounded corners
        border: Border.all(
          color: CupertinoColors.separator,
          width: 0.8, // Slightly thinner border
        ),
        boxShadow: [ // Add a subtle shadow, similar to iOS
          BoxShadow(
            color: CupertinoColors.systemGrey.withOpacity(0.2),
            //spreadRadius: 1, // Removed spreadRadius for a tighter shadow
            blurRadius: 3,
            offset: const Offset(0, 2), // Subtle vertical offset
          ),
        ],
      ),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon( // Using a Material icon, since a close match isn't in cupertino
                  Icons.info_outline,
                  color: CupertinoColors.link, // Use a system color
                  size: 26.0, // Slightly smaller icon
                ),
                const SizedBox(width: 10.0),
                Expanded(
                  child: Text(
                    label,
                    style: TextStyle(
                      fontWeight: FontWeight.bold, // Use bold instead of w600
                      fontSize: 18.0, // slightly larger
                      color: effectiveTextColor, // Use the text color
                      fontFamily:
                      'SF Pro Display', //  Good to set the font to  SF Pro Display
                    ),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10.0),
            Text(
              detection_date,
              style: TextStyle(
                fontSize: 14.0,
                color: CupertinoColors.secondaryLabel,
                fontFamily: 'SF Pro Display',
              ),
            ),
            const SizedBox(height: 8.0),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Confidence:',
                  style: TextStyle(
                    fontSize: 14.0,
                    color: effectiveTextColor, // Use the text color
                    fontFamily: 'SF Pro Display',
                  ),
                ),
                Text(
                  confidencePercentage,
                  style: TextStyle(
                    color: confidenceColor,
                    fontWeight: FontWeight.w600,
                    fontSize: 14.0,
                    fontFamily: 'SF Pro Display',
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6.0),
            ClipRRect(
              borderRadius: BorderRadius.circular(4.0),
              child: LinearProgressIndicator(
                value: confidence,
                backgroundColor: CupertinoColors.lightBackgroundGray, // Use a Cupertino color
                valueColor: AlwaysStoppedAnimation<Color>(confidenceColor),
                minHeight: 5.0,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
