package com.churn.prediction.data.remote.dto

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class ChurnRequestDto(
    @SerialName("tenure") val tenure: Int? = null,
    @SerialName("MonthlyCharges") val monthlyCharges: Double? = null,
    @SerialName("TotalCharges") val totalCharges: Double? = null,
    @SerialName("Contract") val contract: String? = null,
    @SerialName("InternetService") val internetService: String? = null,
    @SerialName("PaymentMethod") val paymentMethod: String? = null,
    @SerialName("gender") val gender: String? = null,
    @SerialName("SeniorCitizen") val seniorCitizen: Int? = null,
    @SerialName("Partner") val partner: String? = null,
    @SerialName("Dependents") val dependents: String? = null,
    @SerialName("PhoneService") val phoneService: String? = null,
    @SerialName("OnlineSecurity") val onlineSecurity: String? = null,
    @SerialName("TechSupport") val techSupport: String? = null,
    @SerialName("StreamingTV") val streamingTv: String? = null,
    @SerialName("PaperlessBilling") val paperlessBilling: String? = null,
)
