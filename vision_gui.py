"""
Animal Vision Simulator - Main GUI

Batch image converter with animal vision simulation capabilities.
"""

from PyQt6.QtWidgets import (  # type: ignore
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QListWidget, QComboBox, QLabel, QFileDialog, QGroupBox,
    QSpinBox, QDoubleSpinBox, QCheckBox, QTabWidget, QTextEdit,
    QSplitter, QProgressBar, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal  # type: ignore
from PyQt6.QtGui import QPixmap, QImage  # type: ignore

from PIL import Image
import numpy as np  # type: ignore
import cv2  # type: ignore
import os
from pathlib import Path
from typing import List, Optional

from animal_profiles import get_profile, list_animals
from vision_processor import VisionProcessor


class ProcessorThread(QThread):
    """Background thread for image processing."""
    progress = pyqtSignal(int, int)  # current, total
    finished = pyqtSignal(list)  # List of output paths
    error = pyqtSignal(str)
    
    def __init__(self, input_files: List[str], output_dir: str, 
                 animal_name: str, settings: dict):
        super().__init__()
        self.input_files = input_files
        self.output_dir = output_dir
        self.animal_name = animal_name
        self.settings = settings
    
    def run(self):
        """Process all images."""
        try:
            profile = get_profile(self.animal_name)
            processor = VisionProcessor(profile)
            
            output_paths = []
            
            for i, input_path in enumerate(self.input_files):
                # Load image
                image = Image.open(input_path)
                
                # Alpha Feature: EXIF Metadata
                brightness_adjust = self.settings['brightness']
                contrast_adjust = self.settings['contrast']
                
                if self.settings.get('use_metadata', False):
                    try:
                        from metadata_processor import extract_metadata, get_lighting_adjustments
                        metadata = extract_metadata(input_path)
                        adjustments = get_lighting_adjustments(metadata)
                        
                        # Apply metadata adjustments
                        brightness_adjust += adjustments['brightness_adjust']
                        contrast_adjust *= adjustments['contrast_adjust']
                    except Exception as e:
                        print(f"Metadata processing failed: {e}")
                
                # Process image
                result = processor.process_image(
                    image,
                    enable_color=self.settings['enable_color'],
                    enable_fov=self.settings['enable_fov'],
                    enable_uv=self.settings['enable_uv'],
                    brightness_adjust=brightness_adjust,
                    contrast_adjust=contrast_adjust,
                    hue_shift=self.settings['hue_shift']
                )
                
                # Save result
                filename = Path(input_path).stem
                output_name = f"{filename}_{self.animal_name}.png"
                output_path = os.path.join(self.output_dir, output_name)
                result.save(output_path)
                output_paths.append(output_path)
                
                # Emit progress
                self.progress.emit(i + 1, len(self.input_files))
            
            self.finished.emit(output_paths)
            
        except Exception as e:
            self.error.emit(str(e))


class AnimalVisionGUI(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.input_files = []
        self.output_files = []
        self.current_preview_input = None
        self.current_preview_output = None
        
        self.setWindowTitle("Animal Vision Simulator")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Top: Animal selection
        top_layout = QHBoxLayout()
        top_layout.addWidget(QLabel("Animal Type:"))
        
        self.animal_combo = QComboBox()
        self.animal_combo.addItems(list_animals())
        self.animal_combo.setCurrentText("Human")
        self.animal_combo.currentTextChanged.connect(self._on_animal_changed)
        top_layout.addWidget(self.animal_combo)
        
        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        top_layout.addWidget(self.info_label, 1)
        
        layout.addLayout(top_layout)
        
        # Middle: Main content (splitter with lists and preview)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel: File lists
        left_panel = self._build_file_panel()
        splitter.addWidget(left_panel)
        
        # Right panel: Preview and settings
        right_panel = self._build_preview_panel()
        splitter.addWidget(right_panel)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        layout.addWidget(splitter)
        
        # Bottom: Progress and actions
        bottom_layout = QHBoxLayout()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        bottom_layout.addWidget(self.progress_bar, 1)
        
        self.convert_btn = QPushButton("Convert Images")
        self.convert_btn.clicked.connect(self._convert_images)
        self.convert_btn.setStyleSheet("font-size: 14pt; padding: 10px;")
        bottom_layout.addWidget(self.convert_btn)
        
        layout.addLayout(bottom_layout)
        
        # Update info
        self._on_animal_changed(self.animal_combo.currentText())
    
    def _build_file_panel(self) -> QWidget:
        """Build the file management panel."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Input files
        input_group = QGroupBox("Input Images")
        input_layout = QVBoxLayout(input_group)
        
        self.input_list = QListWidget()
        self.input_list.itemSelectionChanged.connect(self._on_input_selected)
        input_layout.addWidget(self.input_list)
        
        input_btn_layout = QHBoxLayout()
        add_btn = QPushButton("Add Images")
        add_btn.clicked.connect(self._add_images)
        input_btn_layout.addWidget(add_btn)
        
        camera_btn = QPushButton("📷 Capture Camera")
        camera_btn.clicked.connect(self._capture_from_camera)
        input_btn_layout.addWidget(camera_btn)
        
        remove_btn = QPushButton("Remove Selected")
        remove_btn.clicked.connect(self._remove_selected)
        input_btn_layout.addWidget(remove_btn)
        
        clear_btn = QPushButton("Clear All")
        clear_btn.clicked.connect(self._clear_inputs)
        input_btn_layout.addWidget(clear_btn)
        
        input_layout.addLayout(input_btn_layout)
        layout.addWidget(input_group)
        
        # Output files
        output_group = QGroupBox("Output Images")
        output_layout = QVBoxLayout(output_group)
        
        self.output_list = QListWidget()
        self.output_list.itemSelectionChanged.connect(self._on_output_selected)
        output_layout.addWidget(self.output_list)
        
        output_btn_layout = QHBoxLayout()
        open_btn = QPushButton("Open Output Folder")
        open_btn.clicked.connect(self._open_output_folder)
        output_btn_layout.addWidget(open_btn)
        
        output_layout.addLayout(output_btn_layout)
        layout.addWidget(output_group)
        
        return panel
    
    def _build_preview_panel(self) -> QWidget:
        """Build the preview and settings panel."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Preview tabs
        self.preview_tabs = QTabWidget()
        
        # Input preview
        input_preview = QLabel()
        input_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        input_preview.setMinimumSize(400, 300)
        input_preview.setStyleSheet("border: 1px solid #555; background: #2a2a2a;")
        input_preview.setScaledContents(True)
        self.input_preview = input_preview
        self.preview_tabs.addTab(input_preview, "Original")
        
        # Output preview
        output_preview = QLabel()
        output_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        output_preview.setMinimumSize(400, 300)
        output_preview.setStyleSheet("border: 1px solid #555; background: #2a2a2a;")
        output_preview.setScaledContents(True)
        self.output_preview = output_preview
        self.preview_tabs.addTab(output_preview, "Animal Vision")
        
        layout.addWidget(self.preview_tabs)
        
        # Settings
        settings_group = QGroupBox("Conversion Settings")
        settings_layout = QVBoxLayout(settings_group)
        
        # Enable/disable options
        options_layout = QHBoxLayout()
        
        self.color_check = QCheckBox("Color Transform")
        self.color_check.setChecked(True)
        options_layout.addWidget(self.color_check)
        
        self.fov_check = QCheckBox("FOV Distortion")
        self.fov_check.setChecked(True)
        options_layout.addWidget(self.fov_check)
        
        self.uv_check = QCheckBox("UV/IR Simulation")
        self.uv_check.setChecked(True)
        options_layout.addWidget(self.uv_check)
        
        settings_layout.addLayout(options_layout)
        
        # Adjustments
        adj_layout = QHBoxLayout()
        
        adj_layout.addWidget(QLabel("Brightness:"))
        self.brightness_spin = QDoubleSpinBox()
        self.brightness_spin.setRange(-1.0, 1.0)
        self.brightness_spin.setValue(0.0)
        self.brightness_spin.setSingleStep(0.1)
        adj_layout.addWidget(self.brightness_spin)
        
        adj_layout.addWidget(QLabel("Contrast:"))
        self.contrast_spin = QDoubleSpinBox()
        self.contrast_spin.setRange(0.0, 2.0)
        self.contrast_spin.setValue(1.0)
        self.contrast_spin.setSingleStep(0.1)
        adj_layout.addWidget(self.contrast_spin)
        
        adj_layout.addWidget(QLabel("Hue Shift:"))
        self.hue_spin = QSpinBox()
        self.hue_spin.setRange(-180, 180)
        self.hue_spin.setValue(0)
        self.hue_spin.setSuffix("°")
        adj_layout.addWidget(self.hue_spin)
        
        settings_layout.addLayout(adj_layout)
        
        # Alpha Features Section
        alpha_group = QGroupBox("🧪 Alpha Features (Experimental)")
        alpha_layout = QVBoxLayout(alpha_group)
        
        alpha_warning = QLabel("⚠️ These features are experimental and may not work with all images.")
        alpha_warning.setStyleSheet("color: #ff9800; font-size: 10px;")
        alpha_layout.addWidget(alpha_warning)
        
        # EXIF Metadata checkbox
        metadata_layout = QHBoxLayout()
        self.metadata_check = QCheckBox("Use EXIF Metadata")
        self.metadata_check.setToolTip(
            "Adjust conversion based on image metadata:\n"
            "- ISO, exposure, flash settings\n"
            "- Time of day lighting\n"
            "- White balance correction"
        )
        metadata_layout.addWidget(self.metadata_check)
        
        metadata_info = QLabel("(Auto-adjusts for lighting conditions)")
        metadata_info.setStyleSheet("color: #888; font-size: 9px;")
        metadata_layout.addWidget(metadata_info)
        metadata_layout.addStretch()
        alpha_layout.addLayout(metadata_layout)
        
        # Multi-spectral support checkbox
        multispectral_layout = QHBoxLayout()
        self.multispectral_check = QCheckBox("Multi-Spectral Mode")
        self.multispectral_check.setToolTip(
            "Enable for images with actual UV/IR channels\n"
            "Requires multi-page TIFF from specialized cameras\n"
            "(Full-spectrum, multi-spectral, or dual-camera setups)"
        )
        multispectral_layout.addWidget(self.multispectral_check)
        
        multispectral_info = QLabel("(Requires UV/IR camera)")
        multispectral_info.setStyleSheet("color: #888; font-size: 9px;")
        multispectral_layout.addWidget(multispectral_info)
        multispectral_layout.addStretch()
        alpha_layout.addLayout(multispectral_layout)
        
        settings_layout.addWidget(alpha_group)
        
        # Preview button
        preview_btn = QPushButton("Preview Current Image")
        preview_btn.clicked.connect(self._preview_current)
        settings_layout.addWidget(preview_btn)
        
        layout.addWidget(settings_group)
        
        return panel
    
    def _on_animal_changed(self, animal_name: str):
        """Update info when animal selection changes."""
        # Extract animal key from common name
        animal_key = None
        from animal_profiles import ALL_PROFILES
        for key, profile in ALL_PROFILES.items():
            if profile.common_name == animal_name:
                animal_key = key
                break
        
        if animal_key:
            profile = get_profile(animal_key)
            info = (
                f"<b>{profile.common_name}</b> - {profile.color_type.title()} vision<br>"
                f"FOV: {profile.fov_horizontal}° × {profile.fov_vertical}°<br>"
                f"UV Sensitive: {'Yes' if profile.uv_sensitive else 'No'}, "
                f"Acuity: {profile.acuity_relative:.1%} of human"
            )
            self.info_label.setText(info)
    
    def _add_images(self):
        """Add images to input list."""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Images",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff)"
        )
        
        if files:
            for file in files:
                if file not in self.input_files:
                    self.input_files.append(file)
                    self.input_list.addItem(os.path.basename(file))
    
    def _remove_selected(self):
        """Remove selected input file."""
        selected = self.input_list.currentRow()
        if selected >= 0:
            self.input_files.pop(selected)
            self.input_list.takeItem(selected)
    
    def _capture_from_camera(self):
        """Capture image from default camera."""
        try:
            # Open default camera
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                QMessageBox.warning(self, "Camera Error", "Could not access camera.")
                return
            
            # Read frame
            ret, frame = cap.read()
            cap.release()
            
            if not ret:
                QMessageBox.warning(self, "Capture Error", "Could not capture image from camera.")
                return
            
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Save to temp file
            from pathlib import Path
            import tempfile
            temp_dir = Path(tempfile.gettempdir())
            temp_path = temp_dir / f"animal_vision_capture_{len(self.input_files)}.png"
            
            # Convert to PIL and save
            img = Image.fromarray(frame_rgb)
            img.save(str(temp_path))
            
            # Add to input list
            self.input_files.append(str(temp_path))
            self.input_list.addItem(f"📷 Camera Capture {len(self.input_files)}")
            self.input_list.setCurrentRow(len(self.input_files) - 1)
            
            QMessageBox.information(self, "Success", f"Image captured and saved to:\n{temp_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Capture Error", f"Failed to capture from camera:\n{e}")
    
    def _clear_inputs(self):
        """Clear all input files."""
        self.input_files.clear()
        self.input_list.clear()
        self.output_files.clear()
        self.output_list.clear()
        self.current_preview_input = None
        self.current_preview_output = None
        self.input_preview.clear()
        self.output_preview.clear()
    
    def _on_input_selected(self):
        """Preview selected input image."""
        selected = self.input_list.currentRow()
        if selected >= 0 and selected < len(self.input_files):
            image_path = self.input_files[selected]
            self.current_preview_input = image_path
            
            pixmap = QPixmap(image_path)
            scaled = pixmap.scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio)
            self.input_preview.setPixmap(scaled)
    
    def _on_output_selected(self):
        """Preview selected output image."""
        selected = self.output_list.currentRow()
        if selected >= 0 and selected < len(self.output_files):
            image_path = self.output_files[selected]
            self.current_preview_output = image_path
            
            pixmap = QPixmap(image_path)
            scaled = pixmap.scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio)
            self.output_preview.setPixmap(scaled)
    
    def _preview_current(self):
        """Generate preview of current input with current settings."""
        if not self.current_preview_input:
            QMessageBox.warning(self, "No Image", "Please select an input image first.")
            return
        
        try:
            # Get current animal
            animal_name = self.animal_combo.currentText()
            from animal_profiles import ALL_PROFILES
            animal_key = None
            for key, profile in ALL_PROFILES.items():
                if profile.common_name == animal_name:
                    animal_key = key
                    break
            
            if not animal_key:
                return
            
            # Load and process
            profile = get_profile(animal_key)
            processor = VisionProcessor(profile)
            
            image = Image.open(self.current_preview_input)
            result = processor.process_image(
                image,
                enable_color=self.color_check.isChecked(),
                enable_fov=self.fov_check.isChecked(),
                enable_uv=self.uv_check.isChecked(),
                brightness_adjust=self.brightness_spin.value(),
                contrast_adjust=self.contrast_spin.value(),
                hue_shift=self.hue_spin.value()
            )
            
            # Display preview
            result_array = np.array(result)
            h, w, ch = result_array.shape
            bytes_per_line = ch * w
            q_image = QImage(result_array.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
            pixmap = QPixmap.fromImage(q_image)
            scaled = pixmap.scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio)
            self.output_preview.setPixmap(scaled)
            
            # Switch to output tab
            self.preview_tabs.setCurrentIndex(1)
            
        except Exception as e:
            QMessageBox.critical(self, "Preview Error", f"Failed to generate preview:\n{e}")
    
    def _convert_images(self):
        """Convert all input images."""
        if not self.input_files:
            QMessageBox.warning(self, "No Images", "Please add input images first.")
            return
        
        # Get output directory
        output_dir = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if not output_dir:
            return
        
        # Get animal name
        animal_name = self.animal_combo.currentText()
        from animal_profiles import ALL_PROFILES
        animal_key = None
        for key, profile in ALL_PROFILES.items():
            if profile.common_name == animal_name:
                animal_key = key
                break
        
        if not animal_key:
            return
        
        # Gather settings
        settings = {
            'enable_color': self.color_check.isChecked(),
            'enable_fov': self.fov_check.isChecked(),
            'enable_uv': self.uv_check.isChecked(),
            'brightness': self.brightness_spin.value(),
            'contrast': self.contrast_spin.value(),
            'hue_shift': self.hue_spin.value(),
            'use_metadata': self.metadata_check.isChecked(),
            'use_multispectral': self.multispectral_check.isChecked()
        }
        
        # Start processing thread
        self.processor_thread = ProcessorThread(
            self.input_files,
            output_dir,
            animal_key,
            settings
        )
        self.processor_thread.progress.connect(self._on_progress)
        self.processor_thread.finished.connect(self._on_finished)
        self.processor_thread.error.connect(self._on_error)
        
        self.progress_bar.setVisible(True)
        self.progress_bar.setMaximum(len(self.input_files))
        self.progress_bar.setValue(0)
        self.convert_btn.setEnabled(False)
        
        self.processor_thread.start()
    
    def _on_progress(self, current: int, total: int):
        """Update progress bar."""
        self.progress_bar.setValue(current)
    
    def _on_finished(self, output_paths: List[str]):
        """Processing complete."""
        self.output_files = output_paths
        self.output_list.clear()
        for path in output_paths:
            self.output_list.addItem(os.path.basename(path))
        
        self.progress_bar.setVisible(False)
        self.convert_btn.setEnabled(True)
        
        QMessageBox.information(
            self,
            "Success",
            f"Converted {len(output_paths)} images successfully!"
        )
    
    def _on_error(self, error_msg: str):
        """Processing error."""
        self.progress_bar.setVisible(False)
        self.convert_btn.setEnabled(True)
        
        QMessageBox.critical(self, "Conversion Error", f"Error during conversion:\n{error_msg}")
    
    def _open_output_folder(self):
        """Open the output folder in file explorer."""
        if self.output_files:
            output_dir = os.path.dirname(self.output_files[0])
            os.startfile(output_dir)


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication  # type: ignore
    import sys
    import numpy as np
    
    app = QApplication(sys.argv)
    window = AnimalVisionGUI()
    window.show()
    sys.exit(app.exec())
