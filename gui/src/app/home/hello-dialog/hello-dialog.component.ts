import { Component } from '@angular/core';
import { MatDialogModule } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';

@Component({
  selector: 'app-hello-dialog',
  standalone: true,
  imports: [MatDialogModule, MatButtonModule],
  templateUrl: './hello-dialog.component.html',
  styleUrl: './hello-dialog.component.scss'
})
export class HelloDialogComponent {}
