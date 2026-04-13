package com.churn.prediction

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.churn.prediction.presentation.predict.PredictChurnScreen
import com.churn.prediction.presentation.theme.ChurnPredictionTheme
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            ChurnPredictionTheme {
                PredictChurnScreen()
            }
        }
    }
}
