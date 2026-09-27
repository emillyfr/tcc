import 'package:flutter/material.dart';
import 'package:projetofinal/screens/dashboard/dashboard_screen.dart';

void main() {
  runApp(
    MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData(primarySwatch: Colors.lightGreen),
      home: Dashboard_screen(),
    ),
  );
}
