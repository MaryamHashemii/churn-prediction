package com.churn.prediction.presentation.predict

import com.churn.prediction.domain.model.ChurnPrediction

data class PredictChurnUiState(
    val tenure: String = "",
    val monthlyCharges: String = "",
    val totalCharges: String = "",
    val selectedContract: Int = 0,
    val selectedInternetService: Int = 0,
    val selectedPaymentMethod: Int = 0,
    val seniorCitizen: Boolean = false,
    val partner: Boolean = false,
    val dependents: Boolean = false,
    val phoneService: Boolean = true,
    val paperlessBilling: Boolean = false,
    val isLoading: Boolean = false,
    val prediction: ChurnPrediction? = null,
    val error: String? = null,
)
